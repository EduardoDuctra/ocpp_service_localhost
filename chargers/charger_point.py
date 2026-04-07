import logging
import asyncio
from random import randint
from ocpp.v16 import ChargePoint as Cp
from ocpp.v16 import call, call_result
from ocpp.routing import on
from ocpp.v16.enums import *

from repositories.charger_repository import ChargerRepository
from repositories.config_repository import ConfigRepository
from utils.get_configuration_format import GetConfigurationFormat
from utils.meter_value_format import MeterValueFormat, get_current_value, get_current_utc
from models.enums.charger_status import ChargerStatus
from .charger_manager import charger_manager


class ChargePoint(Cp):
    def __init__(self, id, websocket):
        super().__init__(id, websocket)
        self.meter_value_task = None
        self.heartbeat_task = None
        self._boot_lock = asyncio.Lock()

        config_env = ConfigRepository.get_config()
        self.initial_soc = config_env.initial_soc
        self.final_soc = config_env.final_soc
        self.automatic_charger = config_env.automatic_charger
        self.local_start_id_tag = config_env.id_tag
        self.charger_loop = config_env.charger_loop
        self.send_meter_values = config_env.send_meter_values
        self.no_consumption = config_env.no_consumption
        self.idle_fee = config_env.idle_fee
        self.idle_time = config_env.idle_time
        self.stop_flag = False

    async def safe_call(self, request, timeout=15):
        """Wrapper para chamadas OCPP com timeout e log de erro."""
        try:
            return await asyncio.wait_for(self.call(request), timeout=timeout)
        except asyncio.TimeoutError:
            logging.warning(f"[{self.id}] Timeout enviando {request.__class__.__name__}")
        except Exception as e:
            logging.error(f"[{self.id}] Erro ao enviar {request.__class__.__name__}: {e}")
        return None

    async def send_boot_notification(self, max_retries=5, reset_charger=False, charging=False):
        async with self._boot_lock:
            retries = 0
            while retries < max_retries:
                request = call.BootNotificationPayload(
                    charge_point_model="Voltta Charger",
                    charge_point_vendor="Emobility Voltta",
                    charge_box_serial_number="CBX-24A1Z0-00123",
                    charge_point_serial_number="CP-ABBEVC-00123",
                    firmware_version="v1.2.4-build-0925",
                    iccid="8945001202234567890",
                    imsi="724059876543210",
                    meter_serial_number="MTR-ELSTER-998877",
                    meter_type="SmartMeter-EM340"
                )

                response = await self.safe_call(request)
                if not response:
                    retries += 1
                    await asyncio.sleep(3)
                    continue

                if response.status == RegistrationStatus.accepted:
                    try:
                        charger = ChargerRepository.find_charger(self.id)
                        if charger is None:
                            ChargerRepository.add_charger(self.id, ChargerStatus.available.value)
                        charger_manager.add_charger(self.id, self)
                    except Exception as e:
                        logging.error(f"[{self.id}] Erro ao registrar carregador: {e}")

                    await asyncio.sleep(2)
                    if not charging:
                        await self.send_status_notification()

                    if reset_charger and charging:
                        charger = ChargerRepository.find_charger(self.id)
                        asyncio.create_task(
                            self.send_stop_transaction(transaction_id=charger.transaction_id, reason=Reason.hard_reset)
                        )

                    if self.automatic_charger:
                        await asyncio.sleep(5)
                        asyncio.create_task(self.send_start_transaction())

                    await asyncio.sleep(response.interval)
                    if not self.heartbeat_task or self.heartbeat_task.done():
                        self.heartbeat_task = asyncio.create_task(self.send_heartbeat(response.interval))
                    return

                elif response.status == RegistrationStatus.rejected:
                    retries += 1
                    logging.info(f"[{self.id}] Conexão rejeitada. Tentando novamente...")
                    await asyncio.sleep(response.interval)
                else:
                    logging.warning(f"[{self.id}] Status desconhecido na BootNotification.")
                    break

            logging.error(f"[{self.id}] Máximo de tentativas atingido. Falha ao conectar.")

    async def send_heartbeat(self, heartbeat_interval: int):
        try:
            while True:
                charger = ChargerRepository.find_charger(self.id)
                if self.charger_loop and charger.status == ChargerStatus.available.value:
                    asyncio.create_task(self.send_start_transaction())

                request = call.HeartbeatPayload()
                await self.safe_call(request)
                await asyncio.sleep(heartbeat_interval)
        except asyncio.CancelledError:
            logging.info(f"[{self.id}] Heartbeat cancelado.")
            raise
        except Exception as e:
            logging.error(f"[{self.id}] Erro no heartbeat: {e}")

    async def send_status_notification(self):
        try:
            charger = ChargerRepository.find_charger(self.id)
            request = call.StatusNotificationPayload(
                connector_id=1,
                error_code=ChargePointErrorCode.no_error,
                status=charger.status
            )
            await self.safe_call(request)
        except Exception as e:
            logging.error(f"[{self.id}] Erro no StatusNotification: {e}")

    async def send_meter_value(self):
        await asyncio.sleep(0)
        try:
            while True:
                if self.stop_flag:
                    logging.info(f"[{self.id}] Stop flag ativada — encerrando envio de MeterValues.")
                    break
                charger = ChargerRepository.find_charger(self.id)
                config = ConfigRepository.get_config()
                energy_register = charger.energy_register
                soc = charger.soc

                voltage = 0
                current = 0
                if not self.no_consumption:
                    voltage = randint(380, 390)
                    current = get_current_value(soc)

                if soc == self.initial_soc:
                    ChargerRepository.update_charger(self.id, voltage=voltage, current=current,
                                                     energy_register=energy_register, soc=soc,
                                                     status=ChargerStatus.charging.value)
                    await self.send_status_notification()
                    await asyncio.sleep(2)

                    request = call.MeterValuesPayload(
                        connector_id=1,
                        meter_value=MeterValueFormat.init_sampled_meter_value(None, energy_register, soc),
                        transaction_id=int(charger.transaction_id),
                    )
                    await self.safe_call(request)
                    soc += 1
                    ChargerRepository.update_charger(self.id, soc=soc)
                    await asyncio.sleep(config.meter_value_interval)


                elif self.initial_soc < soc < self.final_soc:
                    if not self.no_consumption:
                        energy_register += randint(760, 820)
                    request = call.MeterValuesPayload(
                        connector_id=1,
                        meter_value=MeterValueFormat.sampled_meter_value(current, energy_register, voltage, soc),
                        transaction_id=int(charger.transaction_id),
                    )
                    await self.safe_call(request)
                    soc += 1
                    ChargerRepository.update_charger(self.id, voltage=voltage, current=current,
                                                     energy_register=energy_register, soc=soc)
                    await asyncio.sleep(config.meter_value_interval)

                elif soc >= self.final_soc:
                    asyncio.create_task(self.send_stop_transaction(transaction_id=charger.transaction_id, reason=Reason.local))
                    break

        except asyncio.CancelledError:
            logging.info(f"[{self.id}] MeterValue task cancelada.")
            raise
        except Exception as e:
            logging.error(f"[{self.id}] Erro em send_meter_value: {e}")

    async def send_stop_transaction(self, transaction_id, status=None, reason=None):
        try:
            self.stop_flag = True
            charger = ChargerRepository.find_charger(self.id)
            if charger.status != ChargerStatus.charging.value or charger.transaction_id != int(transaction_id):
                logging.warning(f"[{self.id}] Tentativa de parar transação inexistente.")
                return

            asyncio.create_task(
                self.send_final_meter_value(transaction_id, status, reason or Reason.other)
            )
        except Exception as e:
            logging.error(f"[{self.id}] Erro ao parar transação: {e}")

    async def send_final_meter_value(self, transaction_id, status=None, reason=Reason.local):
        try:
            charger = ChargerRepository.find_charger(self.id)
            request = call.MeterValuesPayload(
                connector_id=1,
                meter_value=MeterValueFormat.end_sampled_meter_value(
                    None, charger.voltage, charger.energy_register, charger.soc
                ),
                transaction_id=int(transaction_id),
            )
            await self.safe_call(request)

            new_status = status or ChargerStatus.finishing.value
            ChargerRepository.update_charger(self.id, status=new_status)
            await asyncio.sleep(2)
            await self.send_status_notification()

            await asyncio.sleep(2)
            request = call.StopTransactionPayload(
                transaction_id=transaction_id,
                meter_stop=charger.energy_register,
                timestamp=str(get_current_utc()),
                reason=reason
            )
            await self.safe_call(request)

            # Resetar estado
            final_status = ChargerStatus.available.value if not self.idle_fee else ChargerStatus.finishing.value
            ChargerRepository.update_charger(self.id, voltage=0, current=0, soc=0, transaction_id=0, status=final_status)

            if not self.idle_fee:
                await self.send_status_notification()
            else:
                await asyncio.sleep(self.idle_time)
                ChargerRepository.update_charger(self.id, status=ChargerStatus.available.value)
                await self.send_status_notification()

        except Exception as e:
            logging.error(f"[{self.id}] Erro no send_final_meter_value: {e}")
        finally:
            if self.meter_value_task:
                task = self.meter_value_task
                self.meter_value_task = None
                task.cancel()
                try:
                    await asyncio.wait_for(task, timeout=1)
                except (asyncio.CancelledError, asyncio.TimeoutError):
                    logging.info(f"[{self.id}] MeterValue task finalizada.")
                except Exception as e:
                    logging.error(f"[{self.id}] Erro ao finalizar meter_value_task: {e}")

    async def send_start_transaction(self, id_tag=None):
        try:
            self.stop_flag = False
            id_tag = id_tag or self.local_start_id_tag
            charger = ChargerRepository.find_charger(self.id)
            energy_register = charger.energy_register
            request = call.StartTransactionPayload(
                connector_id=1,
                meter_start=energy_register,
                timestamp=str(get_current_utc()),
                id_tag=id_tag
            )
            response = await self.safe_call(request)
            if not response:
                return

            if response.id_tag_info["status"] == "Accepted":
                ChargerRepository.update_charger(self.id, soc=self.initial_soc,
                                                 transaction_id=response.transaction_id,
                                                 status=ChargerStatus.preparing.value)
                await asyncio.sleep(2)
                await self.send_status_notification()

                if self.send_meter_values:
                    if not self.meter_value_task or self.meter_value_task.done():
                        self.meter_value_task = asyncio.create_task(self.send_meter_value())
                else:
                    ChargerRepository.update_charger(self.id, status=ChargerStatus.charging.value)
                    await asyncio.sleep(2)
                    await self.send_status_notification()
        except Exception as e:
            logging.error(f"[{self.id}] Erro no start transaction: {e}")

    # ----------- HANDLERS -----------
    @on(Action.RemoteStartTransaction)
    async def on_remote_start_transaction(self, id_tag, connector_id):
        charger = ChargerRepository.find_charger(self.id)
        if charger.status == ChargerStatus.charging.value:
            return call_result.RemoteStartTransactionPayload(status=RemoteStartStopStatus.rejected)

        asyncio.create_task(self.send_start_transaction(id_tag))
        return call_result.RemoteStartTransactionPayload(status=RemoteStartStopStatus.accepted)

    @on(Action.RemoteStopTransaction)
    async def on_remote_stop_transaction(self, transaction_id):
        charger = ChargerRepository.find_charger(self.id)
        if charger.status == ChargerStatus.charging.value and charger.transaction_id == int(transaction_id):
            asyncio.create_task(self.send_stop_transaction(transaction_id, reason=Reason.remote))
            return call_result.RemoteStopTransactionPayload(status=RemoteStartStopStatus.accepted)
        return call_result.RemoteStopTransactionPayload(status=RemoteStartStopStatus.rejected)

    @on(Action.TriggerMessage)
    async def on_trigger_message(self, requested_message, **kwargs):
        valid_msgs = {"StatusNotification", "BootNotification"}
        if requested_message in valid_msgs:
            asyncio.create_task(self.send_trigger_message(requested_message))
            return call_result.TriggerMessagePayload(status=TriggerMessageStatus.accepted)
        return call_result.TriggerMessagePayload(status=TriggerMessageStatus.not_implemented)

    async def send_trigger_message(self, requested_message):
        await asyncio.sleep(2)
        try:
            if requested_message == "BootNotification":
                await self.safe_call(call.BootNotificationPayload(
                    charge_point_model="Voltta Charger",
                    charge_point_vendor="Emobility Voltta"
                ))
            elif requested_message == "StatusNotification":
                await self.send_status_notification()
        except Exception as e:
            logging.error(f"[{self.id}] Erro no TriggerMessage: {e}")

    @on(Action.GetConfiguration)
    async def on_get_configuration(self, **kwargs):
        try:
            configurations = GetConfigurationFormat.get_configuration()
            requested_keys = kwargs.get('key', [])
            configuration_key, unknown_key = [], []

            if not requested_keys:
                configuration_key = configurations
            else:
                for key in requested_keys:
                    found = next((c for c in configurations if c["key"] == key), None)
                    (configuration_key if found else unknown_key).append(found or key)

            return call_result.GetConfigurationPayload(
                configuration_key=configuration_key, unknown_key=unknown_key
            )
        except Exception as e:
            logging.error(f"[{self.id}] Erro no GetConfiguration: {e}")
            return call_result.GetConfigurationPayload(configuration_key=[], unknown_key=[])

    @on(Action.Reset)
    async def on_reset(self, type):
        try:
            if type not in [e.value for e in ResetType]:
                return call_result.ResetPayload(status=ResetStatus.rejected)

            charger = ChargerRepository.find_charger(self.id)
            if charger.status == ChargerStatus.charging.value:
                asyncio.create_task(self.send_boot_notification(reset_charger=True, charging=True))
            else:
                asyncio.create_task(self.send_boot_notification(reset_charger=True))

            return call_result.ResetPayload(status=ResetStatus.accepted)
        except Exception as e:
            logging.error(f"[{self.id}] Erro no Reset: {e}")
            return call_result.ResetPayload(status=ResetStatus.rejected)

    @on(Action.UnlockConnector)
    async def on_unlock_connector(self, connector_id: int):
        logging.info(f"[{self.id}] UnlockConnector solicitado para conector {connector_id}")
        return call_result.UnlockConnectorPayload(status=UnlockStatus.unlocked)

    @on(Action.ChangeAvailability)
    async def on_change_availability(self, connector_id: int, type: AvailabilityType):
        logging.info(f"[{self.id}] ChangeAvailability solicitado: conector={connector_id}, tipo={type}")

        charger = ChargerRepository.find_charger(self.id)

        if charger.status == ChargerStatus.charging.value:
            logging.info(f"[{self.id}] Carregando — agendando mudança para após término.")
            return call_result.ChangeAvailabilityPayload(status=AvailabilityStatus.scheduled)

        if type == AvailabilityType.inoperative:
            ChargerRepository.update_charger(self.id, status=ChargerStatus.unavailable.value)
            asyncio.create_task(self.send_status_notification())
        else:
            ChargerRepository.update_charger(self.id, status=ChargerStatus.available.value)
            asyncio.create_task(self.send_status_notification())

        return call_result.ChangeAvailabilityPayload(status=AvailabilityStatus.accepted)


