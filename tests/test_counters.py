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



def test_counter_reset_is_recorded(monkeypatch, tmp_path, capsys):
    source = tmp_path / "machine_data.csv"
    output = tmp_path / "counter_reset_records.csv"
    base = datetime(2026, 12, 4, 10, 0, tzinfo=timezone.utc)
    rows = [
        {"machine_id": "M1", "timestamp": base.isoformat(), "total_count": "90000"},
        {"machine_id": "M1", "timestamp": (base + timedelta(seconds=1)).isoformat(), "total_count": "90005"},
        {"machine_id": "M1", "timestamp": (base + timedelta(seconds=2)).isoformat(), "total_count": "12"},
    ]
    write_csv(source, ["machine_id", "timestamp", "total_count"], rows)
    monkeypatch.setattr(counters, "INPUT_FILE", source)
    monkeypatch.setattr(counters, "OUTPUT_FILE", output)
    counters.detect_counter_resets()
    results = read_csv(output)
    assert len(results) == 1
    assert results[0]["previous_count"] == "90005"
    assert results[0]["current_count"] == "12"
    assert results[0]["production_increment"] == "12"
    assert "COUNTER_RESET" in capsys.readouterr().out