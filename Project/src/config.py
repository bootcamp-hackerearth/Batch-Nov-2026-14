import os
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from dotenv import load_dotenv


load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "")
MINOR_STOP_SECONDS = int(os.getenv("MINOR_STOP_SECONDS", "300"))
CLASSIFY_DEADLINE_MINUTES = int(
    os.getenv("CLASSIFY_DEADLINE_MINUTES", "15")
)
GAP_ALERT_MINUTES = int(os.getenv("GAP_ALERT_MINUTES", "10"))
MAX_SAMPLE_SLIP_SECONDS = float(
    os.getenv("MAX_SAMPLE_SLIP_SECONDS", "2")
)
SHIFT_A_START = os.getenv("SHIFT_A_START", "06:00")
SHIFT_B_START = os.getenv("SHIFT_B_START", "14:00")
SHIFT_C_START = os.getenv("SHIFT_C_START", "22:00")
TIMEZONE = os.getenv("TIMEZONE", "UTC")
DATA_GAP_THRESHOLD_SECONDS = GAP_ALERT_MINUTES * 60

def plant_timezone():
    if TIMEZONE.upper() == "UTC":
        return timezone.utc
    if TIMEZONE.lower() == "local":
        return datetime.now().astimezone().tzinfo
    return ZoneInfo(TIMEZONE)


def plant_now():
    return datetime.now(plant_timezone())
