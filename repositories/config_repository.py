import logging

from repositories.database import db
from models.config import Config
import peewee as peewee


class ConfigRepository:
    @staticmethod
    def create_tables():
        try:
            with db:
                db.create_tables([Config], safe=True)
        except Exception as e:
            logging.error(f"Error creating tables: {e}")

    @staticmethod
    def save_config(config_data):
        try:
            config, created = Config.get_or_create(id=1, defaults=config_data)
            if not created:
                Config.update(**config_data).where(Config.id == 1).execute()
            return config
        except Exception as e:
            logging.error(f"Error saving config: {e}")
            return None

    @staticmethod
    def get_config():
        try:
            config = Config.get_by_id(1)
            return config
        except Exception as e:
            logging.error(f"Error get config: {e}")
            return None

    @staticmethod
    def update_config(**kwargs):
        try:
            config = Config.get_by_id(1)
            for field, value in kwargs.items():
                try:
                    setattr(config, field, value)
                except AttributeError:
                    logging.warning(f"Attempt to update non-existent field: {field}")
            config.save()
            return True
        except peewee.DoesNotExist:
            logging.error("Config not found")
            return False
        except Exception as e:
            logging.error(f"Error updating config: {e}")
            return False


class InitializeDatabase:
    try:
        if db.is_closed():
            db.connect()
        db.create_tables([Config], safe=True)
    except Exception as e:
        logging.error(e)


