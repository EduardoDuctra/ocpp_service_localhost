class ChargerManager:
    def __init__(self):
        self.connected_chargers = {}

    def add_charger(self, charger_id, charger):
        self.connected_chargers[charger_id] = charger

    def remove_charger(self, charger_id):
        self.connected_chargers.pop(charger_id, None)

    def get_all_chargers(self):
        return list(self.connected_chargers.values())

    def get_all_charger_ids(self):
        return list(self.connected_chargers.keys())

    def get_charger_point(self, charger_id):
        return self.connected_chargers.get(charger_id)


charger_manager = ChargerManager()
