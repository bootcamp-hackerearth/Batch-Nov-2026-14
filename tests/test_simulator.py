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


def test_simulator_generates_three_machines_and_expected_readings(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    simulator_path = Path(__file__).resolve().parents[1] / "simulator" / "machine_sim.py"
    runpy.run_path(str(simulator_path), run_name="simulator_test_run")
    rows = read_csv(tmp_path / "machine_data.csv")
    assert len(rows) == 45
    assert {row["machine_id"] for row in rows} == {"M1", "M2", "M3"}
    assert any(row["state"] == "STOP" for row in rows)
