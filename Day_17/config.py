import os
from dotenv import load_dotenv

load_dotenv()  # reads .env into os.environ

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-only-insecure-key')

class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///dev.db')

class TestConfig(Config):
    TESTING = True
    DATABASE_URL = 'sqlite:///:memory:'  # never touches real data

class ProductionConfig(Config):
    DEBUG = False
    DATABASE_URL = os.environ['DATABASE_URL']  # no default: crash early if missing (KeyError)
