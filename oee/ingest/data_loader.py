
import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_json(filename: str) -> list[dict]:
    file_path = DATA_DIR / filename

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def load_machines() -> list[dict]:
    return load_json("machines.json")


def load_production() -> list[dict]:
    return load_json("production.json")


def load_downtime() -> list[dict]:
    return load_json("downtime.json")
