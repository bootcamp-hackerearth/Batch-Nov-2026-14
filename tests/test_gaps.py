# import csv
# import runpy
# from datetime import datetime, timedelta, timezone
# from pathlib import Path

# import pytest

# from domain import stops, gaps, counters, classify, oee
# import main

# def write_csv(path, fieldnames, rows):
#     path = Path(path)
#     path.parent.mkdir(parents=True, exist_ok=True)
#     with path.open("w", newline="") as file:
#         writer = csv.DictWriter(file, fieldnames=fieldnames)
#         writer.writeheader()
#         writer.writerows(rows)
#     return path


# def read_csv(path):
#     with Path(path).open("r", newline="") as file:
#         return list(csv.DictReader(file))


# def test_detect_data_gaps_and_alert_threshold(monkeypatch, tmp_path):
#     source = tmp_path / "machine_data.csv"
#     output = tmp_path / "data_gaps.csv"
#     base = datetime(2026, 12, 4, 10, 0, tzinfo=timezone.utc)
#     rows = [
#         {"machine_id": "M1", "timestamp": base.isoformat()},
#         {"machine_id": "M1", "timestamp": (base + timedelta(seconds=60)).isoformat()},
#         {"machine_id": "M1", "timestamp": (base + timedelta(seconds=661)).isoformat()},
#     ]
#     write_csv(source, ["machine_id", "timestamp"], rows)
#     monkeypatch.setattr(gaps, "INPUT_FILE", str(source))
#     monkeypatch.setattr(gaps, "OUTPUT_FILE", str(output))
#     gaps.detect_data_gaps()
#     results = read_csv(output)
#     assert len(results) == 2
#     assert results[0]["status"] == "UNKNOWN"
#     assert results[0]["alert"] == "NO_ALERT"
#     assert results[1]["alert"] == "DATA_GAP_ALERT"



import csv
from datetime import datetime, timedelta, timezone

from domain import gaps


def write_csv(file_path, fieldnames, rows):
    with open(file_path, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def read_csv(file_path):
    with open(file_path, "r", newline="") as file:
        return list(csv.DictReader(file))


def test_detect_data_gaps(monkeypatch, tmp_path, capsys):
    source = tmp_path / "machine_data.csv"
    output = tmp_path / "data_gaps.csv"

    base = datetime(2026, 12, 3, 10, 0, tzinfo=timezone.utc)

    rows = [
        # Missing reading between second 3 and second 5
        {
            "machine_id": "M1",
            "timestamp": (base + timedelta(seconds=3)).isoformat(),
            "state": "RUNNING"
        },
        {
            "machine_id": "M1",
            "timestamp": (base + timedelta(seconds=5)).isoformat(),
            "state": "STOP"
        },

        # Machine stop: should not be detected as a data gap
        {
            "machine_id": "M1",
            "timestamp": (base + timedelta(seconds=6)).isoformat(),
            "state": "STOP"
        },
        {
            "machine_id": "M1",
            "timestamp": (base + timedelta(seconds=7)).isoformat(),
            "state": "RUNNING"
        },
        {
            "machine_id": "M1",
            "timestamp": (base + timedelta(seconds=8)).isoformat(),
            "state": "STOP"
        },
        {
            "machine_id": "M1",
            "timestamp": (base + timedelta(seconds=608)).isoformat(),
            "state": "RUNNING"
        }
    ]

    write_csv(
        source,
        ["machine_id", "timestamp", "state"],
        rows
    )

    monkeypatch.setattr(gaps, "INPUT_FILE", source)
    monkeypatch.setattr(gaps, "OUTPUT_FILE", output)

    gaps.detect_data_gaps()

    results = read_csv(output)
    captured = capsys.readouterr().out

    # Only the 2-second interval should be detected
    assert len(results) == 1

    assert results[0]["machine_id"] == "M1"
    assert results[0]["gap_duration_s"] == "2"
    assert results[0]["status"] == "UNKNOWN"
    assert results[0]["alert"] == "NO_ALERT"

    assert "DATA GAP DETECTED" in captured
    assert "Total data gaps detected: 1" in captured


def test_detect_data_gap_alert(monkeypatch, tmp_path):
    source = tmp_path / "machine_data.csv"
    output = tmp_path / "data_gaps.csv"

    base = datetime(2026, 12, 3, 10, 0, tzinfo=timezone.utc)

    rows = [
        {
            "machine_id": "M1",
            "timestamp": base.isoformat(),
            "state": "RUNNING"
        },
        {
            "machine_id": "M1",
            "timestamp": (base + timedelta(seconds=601)).isoformat(),
            "state": "RUNNING"
        }
    ]

    write_csv(
        source,
        ["machine_id", "timestamp", "state"],
        rows
    )

    monkeypatch.setattr(gaps, "INPUT_FILE", source)
    monkeypatch.setattr(gaps, "OUTPUT_FILE", output)

    gaps.detect_data_gaps()

    results = read_csv(output)

    assert len(results) == 1
    assert results[0]["gap_duration_s"] == "601"
    assert results[0]["alert"] == "DATA_GAP_ALERT"


def test_missing_machine_data_file(monkeypatch, tmp_path, capsys):
    source = tmp_path / "missing_machine_data.csv"
    output = tmp_path / "data_gaps.csv"

    monkeypatch.setattr(gaps, "INPUT_FILE", source)
    monkeypatch.setattr(gaps, "OUTPUT_FILE", output)

    gaps.detect_data_gaps()

    captured = capsys.readouterr().out

    assert "Machine data file not found." in captured
    assert not output.exists()
