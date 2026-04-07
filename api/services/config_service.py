from repositories.config_repository import ConfigRepository
from playhouse.shortcuts import model_to_dict
import logging


class ConfigService:
    @staticmethod
    def get_configs():
        try:
            config = ConfigRepository.get_config()
            return model_to_dict(config)
        except Exception as e:
            logging.error(f"Error retrieving config: {e}")
            return None

    @staticmethod
    def update_config(**kwargs):
        try:
            config = ConfigRepository.update_config(**kwargs)
            return config
        except Exception as e:
            logging.error(e)
            return None

