from enum import Enum


class ChargerStatus(Enum):
    available = "Available"
    preparing = "Preparing"
    charging = "Charging"
    suspended_ev = "SuspendedEV"
    finishing = "Finishing"
    reserved = "Reserved"
    unavailable = "Unavailable"
    faulted = "Faulted"


status_map = {status.name.lower(): status.value for status in ChargerStatus}


def get_status_value(status_name):
    return status_map.get(status_name.lower())


class ChargerErrorStatus(Enum):
    suspended_ev = "SuspendedEV"
    finishing = "Finishing"
    reserved = "Reserved"
    unavailable = "Unavailable"
    faulted = "Faulted"
