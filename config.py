import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "dev-only-insecure-key"
    )
    JSON_SORT_KEYS = False


class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE_URL = os.environ.get(
        "DATABASE_URL",
        "sqlite:///dev.db"
    )


class TestConfig(Config):
    TESTING = True
    DATABASE_URL = "sqlite:///:memory:"


class ProductionConfig(Config):
    DEBUG = False
    DATABASE_URL = os.environ["DATABASE_URL"]