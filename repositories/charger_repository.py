import logging

from repositories.database import db
from models.charger import Charger


class ChargerRepository:

    @staticmethod
    def create_tables():
        try:
            with db:
                db.create_tables([Charger], safe=True)
        except Exception as e:
            logging.error(e)

    @staticmethod
    def add_charger(charger_id, status):
        try:
            charger = Charger.create(
                charger_id=charger_id,
                voltage=0,
                current=0,
                transaction_id=0,
                energy_register=0,
                soc=0,
                status=status
            )
            return charger
        except Exception as e:
            logging.error(e)
            return None

    @staticmethod
    def find_charger(charger_id):
        try:
            charger = Charger.select().where(Charger.charger_id == charger_id).first()
            return charger
        except Exception as e:
            logging.error(f"Error finding charger: {e}")
            return None

    @staticmethod
    def get_all_chargers_status():
        try:
            return Charger.select(Charger.charger_id, Charger.status).dicts()
        except Exception as e:
            logging.error(e)
            return []

    @staticmethod
    def update_charger(charger_id, **kwargs):
        try:
            charger = Charger.get(Charger.charger_id == charger_id)
            allowed_fields = ['voltage', 'current', 'transaction_id', 'energy_register', 'soc', 'status']
            for field, value in kwargs.items():
                if field in allowed_fields:
                    if hasattr(charger, field):
                        setattr(charger, field, value)
            charger.save()
            return charger
        except Exception as e:
            logging.error(e)
            return None


class InitializeDatabase:
    try:
        if db.is_closed():
            db.connect()
        db.create_tables([Charger], safe=True)
    except Exception as e:
        logging.error(e)

