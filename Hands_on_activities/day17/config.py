import os
from dotenv import load_dotenv

load_dotenv()


class MissingConfigError(RuntimeError):
    """Raised when a required production environment variable is missing."""


def _require_env(key: str) -> str:
    value = os.environ.get(key)
    if not value:
        raise MissingConfigError(
            f"Missing required production environment variable: '{key}'"
        )
    return value


class Config:
    SECRET_KEY: str = os.environ.get('SECRET_KEY', 'dev-only-insecure-key')
    API_PREFIX: str = os.environ.get('API_PREFIX', '/api/v1')
    JSON_SORT_KEYS: bool = False


class DevelopmentConfig(Config):
    DEBUG: bool = True
    DATABASE_URL: str = os.environ.get('DATABASE_URL', 'sqlite:///dev.db')


class TestConfig(Config):
    TESTING: bool = True
    DEBUG: bool = False
    DATABASE_URL: str = 'sqlite:///:memory:'


class ProductionConfig(Config):
    DEBUG: bool = False
    # Evaluated when ProductionConfig is instantiated or accessed; see helper below
    @property
    def DATABASE_URL(self) -> str:
        return _require_env('DATABASE_URL')

    @property
    def SECRET_KEY(self) -> str:  # type: ignore[override]
        return _require_env('SECRET_KEY')


# Note on .gitignore verification (Assignment 2, Task 1.2):
# Matching line in .gitignore: `.env`
#
# Reflection (Assignment 2):
# `ProductionConfig` must fail fast when `DATABASE_URL` or `SECRET_KEY` is missing
# because silently falling back to a local SQLite database or an insecure hardcoded
# secret key in production would cause data loss or critical security vulnerabilities.
# Conversely, `DevelopmentConfig` uses `os.environ.get(..., default)` so developers can
# clone the repository and run the server immediately without extra setup friction.