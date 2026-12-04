import json
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def load_json(file_name: str, default: Any = None) -> Any:
    file_path = DATA_DIR / file_name

    if not file_path.exists():
        return default

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_json(file_name: str, data: Any) -> None:
    DATA_DIR.mkdir(exist_ok=True)

    file_path = DATA_DIR / file_name

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)