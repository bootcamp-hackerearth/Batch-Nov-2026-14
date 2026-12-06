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


def test_get_shift():
    assert oee.get_shift(datetime(2026, 12, 4, 6, 0)) == "A"
    assert oee.get_shift(datetime(2026, 12, 4, 14, 0)) == "B"
    assert oee.get_shift(datetime(2026, 12, 4, 22, 0)) == "C"


def test_calculate_total_count_handles_reset():
    records = [
        {"total_count": "90000"}, {"total_count": "90005"},
        {"total_count": "12"}, {"total_count": "17"},
    ]
    assert oee.calculate_total_count(records) == 22


def test_calculate_oee_creates_output(monkeypatch, tmp_path, capsys):
    machine_file = tmp_path / "machine_data.csv"
    stop_file = tmp_path / "stop_records.csv"
    output_file = tmp_path / "oee_records.csv"
    base = datetime(2026, 12, 4, 10, 0, tzinfo=timezone.utc)
    write_csv(machine_file, ["machine_id", "timestamp", "total_count"], [
        {"machine_id": "M1", "timestamp": base.isoformat(), "total_count": "100"},
        {"machine_id": "M1", "timestamp": (base + timedelta(seconds=1)).isoformat(), "total_count": "110"},
    ])
    write_csv(stop_file, ["machine_id", "is_minor", "start_ts", "duration_s"], [])
    monkeypatch.setattr(oee, "MACHINE_DATA_FILE", str(machine_file))
    monkeypatch.setattr(oee, "STOP_DATA_FILE", str(stop_file))
    monkeypatch.setattr(oee, "OUTPUT_FILE", str(output_file))
    oee.calculate_oee()
    results = read_csv(output_file)

    assert len(results) == 1
    assert results[0]["machine_id"] == "M1"
    assert results[0]["total_count"] == "10"

    # Check OEE calculation results
    assert float(results[0]["availability"]) == pytest.approx(1.0)
    assert float(results[0]["performance"]) == pytest.approx(0.0208, abs=0.0001)
    assert float(results[0]["quality"]) == pytest.approx(0.0)
    assert float(results[0]["oee"]) == pytest.approx(0.0)

    assert "OEE calculation completed" in capsys.readouterr().out

