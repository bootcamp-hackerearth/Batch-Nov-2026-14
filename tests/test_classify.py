import csv
import runpy
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from domain import stops, gaps, counters, classify, oee
import main

def write_csv(path, fieldnames, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return path


def read_csv(path):
    with Path(path).open("r", newline="") as file:
        return list(csv.DictReader(file))

def test_classify_major_stop(monkeypatch, tmp_path):
    source = tmp_path / "stop_records.csv"
    output = tmp_path / "classified_stops.csv"
    now = datetime.now().astimezone()
    rows = [{
        "stop_id": "S1", "machine_id": "M1", "start_ts": (now - timedelta(minutes=5)).isoformat(),
        "end_ts": now.isoformat(), "duration_s": "400", "stop_type": "MAJOR", "is_minor": "False"
    }]
    write_csv(source, ["stop_id", "machine_id", "start_ts", "end_ts", "duration_s", "stop_type", "is_minor"], rows)
    monkeypatch.setattr(classify, "INPUT_FILE", str(source))
    monkeypatch.setattr(classify, "OUTPUT_FILE", str(output))
    answers = iter(["1", "1", "Tester"])
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(answers))
    classify.classify_major_stops()
    results = read_csv(output)
    assert len(results) == 1
    assert results[0]["category"] == "Equipment"
    assert results[0]["reason_code"] == "MOTOR_FAILURE"
    assert results[0]["classified_by"] == "Tester"