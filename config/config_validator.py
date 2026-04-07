import logging

from dotenv import load_dotenv
import os
from repositories.config_repository import ConfigRepository
from repositories.charger_repository import InitializeDatabase as InitializeChargerDatabase
from repositories.config_repository import InitializeDatabase as InitializeConfigDatabase
load_dotenv()

welcome_art = """

 ██████ ██   ██  █████  ██████   ██████  ███████ ██████      ███████ ███    ███ ██    ██ ██       █████  ████████  ██████  ██████  
██      ██   ██ ██   ██ ██   ██ ██       ██      ██   ██     ██      ████  ████ ██    ██ ██      ██   ██    ██    ██    ██ ██   ██ 
██      ███████ ███████ ██████  ██   ███ █████   ██████      █████   ██ ████ ██ ██    ██ ██      ███████    ██    ██    ██ ██████  
██      ██   ██ ██   ██ ██   ██ ██    ██ ██      ██   ██     ██      ██  ██  ██ ██    ██ ██      ██   ██    ██    ██    ██ ██   ██ 
 ██████ ██   ██ ██   ██ ██   ██  ██████  ███████ ██   ██     ███████ ██      ██  ██████  ███████ ██   ██    ██     ██████  ██   ██ 

"""


class ConfigEnv:
    def __init__(self, elsif=None):
        self.single_charger = self.get_boolean_env_var(os.getenv('SINGLE_CHARGER'))
        self.charger_id = os.getenv('CHARGER_ID')
        self.automatic_charger = self.get_boolean_env_var(os.getenv('AUTOMATIC_CHARGER'))
        self.start_number = self.get_int_env_var(os.getenv('START_NUMBER'))
        self.number_of_chargers = self.get_int_env_var(os.getenv('NUMBER_OF_CHARGERS'))
        self.initial_soc = self.get_int_env_var(os.getenv('INITIAL_SOC'))
        self.final_soc = self.get_int_env_var(os.getenv('FINAL_SOC'))
        self.app_env = os.getenv('APP_ENV')
        app_env_temp = self.app_env.lower()
        if app_env_temp == 'qa':
            self.server_url = os.getenv('SERVER_URL_QA')
        elif app_env_temp == 'dev':
            self.server_url = os.getenv('SERVER_URL_DEV')
        elif app_env_temp == 'prod':
            self.server_url = os.getenv('SERVER_URL_PROD')
        elif app_env_temp == 'local':
            self.server_url = os.getenv('SERVER_URL_LOCAL')
        self.meter_value_interval = self.get_int_env_var(os.getenv('METER_VALUE_INTERVAL'))
        self.id_tag = os.getenv('ID_TAG')
        self.charger_loop = self.get_boolean_env_var(os.getenv('CHARGER_LOOP'))
        self.delay_start = self.get_int_env_var(os.getenv('DELAY_START'))
        self.server_port = self.get_int_env_var(os.getenv('SERVER_PORT'))
        self.connection_interval = self.get_int_env_var(os.getenv('CONNECTION_INTERVAL'))
        self.single_charger = self.get_boolean_env_var(os.getenv('SINGLE_CHARGER'))
        self.send_meter_values = self.get_boolean_env_var(os.getenv('SEND_METER_VALUES'))
        self.no_consumption = self.get_boolean_env_var(os.getenv('NO_CONSUMPTION'))
        self.auth_header = self.get_boolean_env_var(os.getenv('AUTH_HEADER'))
        self.auth_password = os.getenv('AUTH_PASSWORD')
        self.idle_fee = self.get_boolean_env_var(os.getenv('IDLE_FEE'))
        self.idle_time = self.get_int_env_var(os.getenv('IDLE_TIME'))


        logging.info(welcome_art)
        logging.info("Carregando variáveis de ambiente...")

        if self.single_charger:
            logging.info("Modo de operação setado para 1 carregador.")
        else:
            logging.info(
                f"Modo de operação setado para múltiplos carregadores: começando em {self.charger_id}{self.start_number} ate {self.charger_id}{self.number_of_chargers + self.start_number - 1}.")

        if self.automatic_charger:
            logging.info("Emulador setado para início automático de recarga.")

        if self.start_number < 0 or self.number_of_chargers <= 0:
            raise ValueError("START_NUMBER e NUMBER_OF_CHARGERS devem ser números positivos.")

        if self.initial_soc < 0 or self.final_soc < 0 or self.initial_soc >= self.final_soc:
            raise ValueError(
                "INITIAL_SOC e FINAL_SOC devem ser números positivos e INITIAL_SOC deve ser menor que o FINAL_SOC.")
        config_data = {
            'single_charger': self.single_charger,
            'charger_id': self.charger_id,
            'automatic_charger':self.automatic_charger,
            'start_number': self.start_number,
            'number_of_chargers': self.number_of_chargers,
            'initial_soc': self.initial_soc,
            'final_soc': self.final_soc,
            'server_url': self.server_url,
            'meter_value_interval': self.meter_value_interval,
            'id_tag': self.id_tag,
            'charger_loop': self.charger_loop,
            'delay_start': self.delay_start,
            'server_port': self.server_port,
            'connection_interval': self.connection_interval,
            'send_meter_values': self.send_meter_values,
            'no_consumption': self.no_consumption,
            'auth_header': self.auth_header,
            'auth_password': self.auth_password,
            'idle_fee': self.idle_fee,
            'idle_time': self.idle_time
        }
        InitializeChargerDatabase()
        InitializeConfigDatabase()
        ConfigRepository.save_config(config_data)

    def get_boolean_env_var(self, var_name):
        value = var_name.lower()
        if value in ('true', '1', 't', 'y', 'yes'):
            return True
        elif value in ('false', '0', 'f', 'n', 'no'):
            return False
        else:
            raise ValueError(f"{var_name} deve ser 'True' ou 'False'.")

    def get_int_env_var(self, var_name):
        try:
            value = int(var_name)
            if value < 0:
                raise ValueError(f"{var_name} deve ser um número inteiro positivo.")
            return value
        except ValueError:
            raise ValueError(f"{var_name} deve ser um número inteiro e positivo.")

    def determine_server_url(self, var_name):
        app_env_temp = var_name.lower()
        if app_env_temp == 'qa':
            server_url = os.getenv('SERVER_URL_QA')
        elif app_env_temp == 'dev':
            server_url = os.getenv('SERVER_URL_DEV')
        elif app_env_temp == 'prod':
            server_url = os.getenv('SERVER_URL_PROD')
        else:
            server_url = os.getenv('SERVER_URL_LOCAL')
        return server_url
