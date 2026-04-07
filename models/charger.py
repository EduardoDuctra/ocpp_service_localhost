import peewee as peewee
from repositories.database import db


class Charger(peewee.Model):
    id = peewee.IntegerField(primary_key=True)
    charger_id = peewee.CharField(unique=True)
    energy_register = peewee.IntegerField()
    voltage = peewee.IntegerField()
    current = peewee.IntegerField()
    transaction_id = peewee.IntegerField()
    soc = peewee.IntegerField()
    status = peewee.CharField()

    class Meta:
        database = db

    def to_dict(self):
        return {
            'id': self.id,
            'charger_id': self.charger_id,
            'energy_register': self.energy_register,
            'voltage': self.voltage,
            'current': self.current,
            'transaction_id': self.transaction_id,
            'soc': self.soc,
            'status': self.status,
        }


db.connect()
db.create_tables([Charger], safe=True)

