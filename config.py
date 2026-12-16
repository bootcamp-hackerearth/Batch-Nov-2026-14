import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "dev-only-insecure-key"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_SORT_KEYS = False

    MACHINE_STATES = (
    "RUN",
    "STOP",
    "PLANNED_STOP",
    "OFF",
    "UNKNOWN"
    )

    MINOR_STOP_SECONDS = 300
    CLASSIFY_DEADLINE_MINUTES = 15
    GAP_ALERT_MINUTES = 10
    SAMPLE_INTERVAL_SECONDS = 1

    SHIFT_A_START = "06:00"
    SHIFT_B_START = "14:00"
    SHIFT_C_START = "22:00"

    TIMEZONE = "Asia/Kolkata"

    STOP_CATEGORIES = (
        "equipment",
        "material",
        "changeover",
        "operator",
        "quality",
        "other"
    )

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL")


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class ProductionConfig(Config):
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL"]

