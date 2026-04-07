import peewee as peewee
from repositories.database import db


class Config(peewee.Model):
    id = peewee.AutoField()
    single_charger = peewee.BooleanField()
    charger_id = peewee.CharField()
    automatic_charger = peewee.BooleanField()
    start_number = peewee.IntegerField()
    number_of_chargers = peewee.IntegerField()
    initial_soc = peewee.IntegerField()
    final_soc = peewee.IntegerField()
    server_url = peewee.CharField()
    meter_value_interval = peewee.IntegerField()
    id_tag = peewee.CharField()
    charger_loop = peewee.BooleanField()
    delay_start = peewee.IntegerField()
    server_port = peewee.IntegerField()
    connection_interval = peewee.IntegerField()
    send_meter_values = peewee.BooleanField()
    no_consumption = peewee.BooleanField()
    idle_fee = peewee.BooleanField()
    idle_time = peewee.IntegerField()

    class Meta:
        database = db
