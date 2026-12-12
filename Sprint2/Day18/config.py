import os 
class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in prod")
class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///dev.db")

class TestConfig:
    TESTING = True
    DEBUG = False
    DATABASE_URL = "sqlite:///:memory:"

class ProductionConfig(Config):
    DEBUG = False
    DATABASE_URL = os.environ["DATABASE_URL"]