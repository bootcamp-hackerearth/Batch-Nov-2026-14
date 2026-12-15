import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url

EXPECTED_TABLES = {
    "machine", "machine_state_ts", "stop_event", "planned_interval", "data_gap",
    "counter_event", "alert", "oee_shift", "machine_status",
}


def load_url() -> str:
    """Step 1: configuration. Real environment variables win over .env."""
    load_dotenv()
    url = os.getenv("DATABASE_URL")
    if not url:
        raise ValueError("DATABASE_URL is missing (put it in .env or set it in the terminal)")
    if not url.startswith("mysql+pymysql://"):
        raise ValueError("DATABASE_URL must start with mysql+pymysql://")
    return url


def main():
    try:
        url = load_url()
    except ValueError as error:
        print(f"Configuration Error: {error}")
        raise SystemExit(1)
    shown = make_url(url).render_as_string(hide_password=True)
    print(f"Configuration loaded: {shown}")

    # Step 2: connection.
    try:
        engine = create_engine(url, pool_pre_ping=True)
        with engine.connect() as conn:
            version = conn.execute(text("SELECT VERSION()")).scalar()
            database = conn.execute(text("SELECT DATABASE()")).scalar()
        print(f"Connected: MySQL {version}, database '{database}'")
    except Exception as error:
        print(f"Connection Error: {error}")
        raise SystemExit(1)

    # Step 3: tables.
    existing = set(inspect(engine).get_table_names())
    missing = EXPECTED_TABLES - existing
    if missing:
        print(f"Missing tables: {sorted(missing)}  ->  run: python -m scripts.init_db")
    else:
        print("All 9 tables present")


if __name__ == "__main__":
    main()