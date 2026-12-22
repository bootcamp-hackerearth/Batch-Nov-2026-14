import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url

from config import Settings

EXPECTED_TABLES = {
    "machine", "machine_state_ts", "stop_event", "planned_interval", "data_gap",
    "counter_event", "alert", "oee_shift", "machine_status",
}


def load_url() -> str:
    """Load DATABASE_URL, falling back to the application default."""
    load_dotenv()
    return os.getenv("DATABASE_URL", Settings().DATABASE_URL)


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
            conn.execute(text("SELECT 1"))
        print(f"Connected: {engine.dialect.name}, database '{make_url(url).database}'")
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