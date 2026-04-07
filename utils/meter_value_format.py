from datetime import datetime, timezone
from random import randint


def get_current_utc():
    utc_now = datetime.now(timezone.utc)
    return utc_now.strftime("%Y-%m-%dT%H:%M:%S.%f") + "Z"


def get_current_value(soc: int):
    if 0 <= soc <= 80:
        return randint(120, 125)
    if 81 <= soc <= 85:
        return randint(60, 75)
    if 86 <= soc <= 90:
        return randint(25, 45)
    if 91 <= soc <= 95:
        return randint(13, 20)
    if 96 <= soc <= 100:
        return randint(2, 7)


class MeterValueFormat:

    @staticmethod
    def sampled_meter_value(current: int, energy_register: int, voltage: int, soc: int):
        sample_meter_values = [
            {
                "sampled_value": [
                    {
                        "unit": "A",
                        "context": "Sample.Periodic",
                        "measurand": "Current.Import",
                        "phase": "L1",
                        "value": str(current)
                    },
                    {
                        "unit": "Wh",
                        "context": "Sample.Periodic",
                        "format": "Raw",
                        "measurand": "Energy.Active.Import.Register",
                        "location": "Outlet",
                        "value": str(energy_register)  # + 750~830
                    },
                    {
                        "unit": "W",
                        "context": "Sample.Periodic",
                        "measurand": "Power.Active.Import",
                        "value": str(voltage * current)  # 47000 ~49000
                    },
                    {
                        "unit": "Percent",
                        "context": "Sample.Periodic",
                        "measurand": "SoC",
                        "location": "EV",
                        "value": str(soc) + ".0"
                    },
                    {
                        "unit": "V",
                        "context": "Sample.Periodic",
                        "measurand": "Voltage",
                        "phase": "L1",
                        "value": str(voltage)
                    }
                ],
                "timestamp": get_current_utc()
            }
        ]
        return sample_meter_values

    @staticmethod
    def init_sampled_meter_value(self, energy_register: int, soc: int):
        sample_meter_values = [
            {
                "sampledValue": [
                    {
                        "unit": "A",
                        "context": "Transaction.Begin",
                        "measurand": "Current.Import",
                        "phase": "L1",
                        "value": "0"
                    },
                    {
                        "unit": "Wh",
                        "context": "Transaction.Begin",
                        "format": "Raw",
                        "measurand": "Energy.Active.Import.Register",
                        "location": "Outlet",
                        "value": str(energy_register)
                    },
                    {
                        "unit": "W",
                        "context": "Transaction.Begin",
                        "measurand": "Power.Active.Import",
                        "value": "0"
                    },
                    {
                        "unit": "Percent",
                        "context": "Transaction.Begin",
                        "measurand": "SoC",
                        "location": "EV",
                        "value": str(soc) + ".0"
                    },
                    {
                        "unit": "V",
                        "context": "Transaction.Begin",
                        "measurand": "Voltage",
                        "phase": "L1",
                        "value": "0"
                    }
                ],
                "timestamp": get_current_utc()
            }
        ]
        return sample_meter_values

    @staticmethod
    def end_sampled_meter_value(self, voltage: int, energy_register: int, soc: int):
        sample_meter_values = [
            {
                "sampledValue": [
                    {
                        "unit": "A",
                        "context": "Transaction.End",
                        "measurand": "Current.Import",
                        "phase": "L1",
                        "value": "0"
                    },
                    {
                        "unit": "Wh",
                        "context": "Transaction.End",
                        "format": "Raw",
                        "measurand": "Energy.Active.Import.Register",
                        "location": "Outlet",
                        "value": str(energy_register)
                    },
                    {
                        "unit": "W",
                        "context": "Transaction.End",
                        "measurand": "Power.Active.Import",
                        "value": "0"
                    },
                    {
                        "unit": "Percent",
                        "context": "Transaction.End",
                        "measurand": "SoC",
                        "location": "EV",
                        "value": str(soc) + ".0"
                    },
                    {
                        "unit": "V",
                        "context": "Transaction.End",
                        "measurand": "Voltage",
                        "phase": "L1",
                        "value": str(voltage)
                    }
                ],
                "timestamp": get_current_utc()
            }
        ]
        return sample_meter_values
