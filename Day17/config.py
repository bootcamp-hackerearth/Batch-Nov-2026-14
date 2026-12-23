import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-insecure-key")


class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///dev.db")


class TestConfig(Config):
    TESTING = True
    DATABASE_URL = "sqlite:///:memory:"


class ProductionConfig(Config):
    DEBUG = False

# DATABASE_URL is required. create_app reads it with os.environ[] only when this production configuration is selected.