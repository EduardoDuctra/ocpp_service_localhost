from chargers.charger_manager import charger_manager
from repositories.charger_repository import ChargerRepository
from chargers.charger_point import ChargePoint
from models.enums.charger_status import ChargerStatus, ChargerErrorStatus, status_map
import logging
import asyncio

class ChargerService:
    @staticmethod
    async def get_connected_chargers():
        try:
            charger_ids = charger_manager.get_all_charger_ids()
            return {
                "count": len(charger_ids),
                "chargers": charger_ids
            }
        except Exception as e:
            logging.error(e)
            return {
                "count": 0,
                "chargers": []
            }

    @staticmethod
    async def get_all_chargers_status():
        loop = asyncio.get_running_loop()
        chargers = await loop.run_in_executor(None, ChargerRepository.get_all_chargers_status)
        return [{'charger_id': charger['charger_id'], 'status': charger['status']} for charger in chargers]

    @staticmethod
    def get_charger_status(charger_id):
        charger = ChargerRepository.find_charger(charger_id)
        if charger:
            return {'charger_id': charger.charger_id, 'status': charger.status}
        else:
            return None

    @staticmethod
    async def update_charger_status(charger_id, new_status_api):
        try:
            new_status = ChargerStatus[new_status_api.lower()].value
        except KeyError:
            logging.error(f"Status inválido: {new_status_api}")
            return {"error": "Status inválido."}
        try:
            connected_charger = charger_manager.get_charger_point(charger_id)
            if connected_charger is None:
                return None
            if connected_charger.id:
                charger = ChargerRepository.find_charger(connected_charger.id)
                if new_status.lower() in [status.value.lower() for status in ChargerErrorStatus]:
                    if charger.status.lower() == ChargerStatus.charging.value.lower():
                        if isinstance(connected_charger, ChargePoint):
                            await connected_charger.send_stop_transaction(
                                transaction_id=charger.transaction_id,
                                status=status_map[new_status.lower()]
                            )
                            logging.info(f"Carregamento do carregador {charger_id} sera parado com o status {new_status_api}.")
                        else:
                            logging.error(f"O objeto conectado não é uma instância válida de ChargePoint.")
                        return charger.to_dict()
                if new_status.lower() in [status.value.lower() for status in ChargerStatus]:
                    update_fields = {
                        'status': status_map[new_status.lower()]
                    }
                    ChargerRepository.update_charger(connected_charger.id, **update_fields)
                    if isinstance(connected_charger, ChargePoint):
                        await connected_charger.send_status_notification()
                    return charger.to_dict()
                if charger.status.lower() != ChargerStatus.charging.value.lower():
                    update_fields = {
                        'status': status_map[new_status.lower()]
                    }
                    ChargerRepository.update_charger(connected_charger.id, **update_fields)
                    if isinstance(connected_charger, ChargePoint):
                        await connected_charger.send_status_notification()
                    return charger.to_dict()
        except Exception as e:
            logging.error(e)

