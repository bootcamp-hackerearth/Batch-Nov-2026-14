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



def test_detect_stops_writes_minor_and_major_stops(monkeypatch, tmp_path, capsys):
    source = tmp_path / "machine_data.csv"
    output = tmp_path / "stop_records.csv"
    base = datetime(2026, 12, 4, 10, 0, tzinfo=timezone.utc)
    rows = [
        {"machine_id": "M1", "state": "RUNNING", "timestamp": base.isoformat()},
        {"machine_id": "M1", "state": "STOP", "timestamp": (base + timedelta(seconds=1)).isoformat()},
        {"machine_id": "M1", "state": "RUNNING", "timestamp": (base + timedelta(seconds=3)).isoformat()},
        {"machine_id": "M1", "state": "STOP", "timestamp": (base + timedelta(seconds=4)).isoformat()},
        {"machine_id": "M1", "state": "RUNNING", "timestamp": (base + timedelta(seconds=305)).isoformat()},
    ]
    write_csv(source, ["machine_id", "state", "timestamp"], rows)
    monkeypatch.setattr(stops, "INPUT_FILE", str(source))
    monkeypatch.setattr(stops, "OUTPUT_FILE", str(output))
    stops.detect_stops()
    results = read_csv(output)
    assert [row["stop_type"] for row in results] == ["MINOR", "MAJOR"]
    assert "Total stops detected: 2" in capsys.readouterr().out
