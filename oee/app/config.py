import os
from dataclasses import dataclass
import os
from dotenv import load_dotenv, dotenv_values
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://localhost/oee")
    MINOR_STOP_SECONDS: int = 300          # R-01
    CLASSIFY_DEADLINE_MINUTES: int = 15    # R-05
    GAP_SECONDS: int = 60                  # F-05: silence longer than this = data gap
    GAP_ALERT_MINUTES: int = 10            # F-05: gap this long raises an alert
    SAMPLE_INTERVAL_S: int = 1             # R-07: expected sampling
    SAMPLE_WARN_S: int = 2                 # R-07: slower than this = quality warning
    SHIFT_A_START: str = "06:00"           # R-02
    SHIFT_B_START: str = "14:00"
    SHIFT_C_START: str = "22:00"
    SHIFT_HOURS: int = 8
    TIMEZONE: str = "Asia/Kolkata"         # plant time