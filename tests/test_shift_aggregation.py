
from datetime import datetime

from app.services.shift_aggregation import ShiftAggregator
from app.services.shift_management import get_shift_info

def test_production_aggregation():

    aggregator = ShiftAggregator()

    reading = {
        "machine_id": "M001",
        "ts": datetime(2026, 12, 12, 10, 0).isoformat()
    }

    counter_result = {
        "production": 10,
        "rejected_production": 2,
        "good_production": 8
    }

    result = aggregator.process_reading(reading, counter_result)

    assert result["total_count"] == 10
    assert result["rejected_count"] == 2
    assert result["good_count"] == 8


def test_multiple_readings():

    aggregator = ShiftAggregator()

    reading = {
        "machine_id": "M001",
        "ts": datetime(2026, 12, 12, 10, 0).isoformat()
    }

    first_result = {
        "production": 5,
        "rejected_production": 1,
        "good_production": 4
    }

    second_result = {
        "production": 3,
        "rejected_production": 0,
        "good_production": 3
    }

    aggregator.process_reading(reading, first_result)
    result = aggregator.process_reading(reading, second_result)

    assert result["total_count"] == 8
    assert result["rejected_count"] == 1
    assert result["good_count"] == 7


def test_planned_stop_aggregation():
    aggregator = ShiftAggregator()

    event = {
        "machine_id": "M002",
        "start_ts": datetime(2026, 12, 10, 10, 0, 0),
        "end_ts": datetime(2026, 12, 10, 10, 5, 0),
        "duration_s": 300
    }

    result = aggregator.add_planned_stop(event)

    assert len(result) == 1
    assert result[0]["shift"] == "A"
    assert result[0]["duration_minutes"] == 5

    shift_record = aggregator.get_shift_record(
        "M002",
        datetime(2026, 12, 10, 10, 0)
    )

    assert shift_record["planned_stop_minutes"] == 5

def test_minor_stop_not_aggregated():
    aggregator = ShiftAggregator()

    event = {
        "machine_id": "M001",
        "start_ts": datetime(2026, 12, 10, 10, 0, 0),
        "duration_s": 5,
        "is_minor": True
    }

    result = aggregator.add_major_stop(event)

    assert result is None
    
def test_add_data_gap():
    aggregator = ShiftAggregator()

    event = {
        "machine_id": "M001",
        "start_ts": datetime(2026, 12, 10, 10, 0),
        "end_ts": datetime(2026, 12, 10, 10, 5),
        "duration_s": 300,
        "status": "closed"
    }

    result = aggregator.add_data_gap(event)

    assert len(result) == 1
    assert result[0]["shift"] == "A"
    assert result[0]["duration_minutes"] == 5

    shift_record = aggregator.get_shift_record(
        "M001",
        datetime(2026, 12, 10, 10, 0)
    )

    assert shift_record["gap_minutes"] == 5
    
def test_split_stop_across_shifts():

    aggregator = ShiftAggregator()

    start_time = datetime(2026, 12, 12, 13, 50)
    end_time = datetime(2026, 12, 12, 14, 10)

    result = aggregator.split_duration_by_shift(
        "M001",
        start_time,
        end_time
    )

    assert len(result) == 2

    assert result[0]["shift"] == "A"
    assert result[0]["duration_minutes"] == 10

    assert result[1]["shift"] == "B"
    assert result[1]["duration_minutes"] == 10
    
def test_major_stop_aggregation():
    aggregator = ShiftAggregator()

    event = {
        "machine_id": "M001",
        "start_ts": datetime(2026, 12, 10, 10, 0, 0),
        "end_ts": datetime(2026, 12, 10, 10, 5, 0),
        "duration_s": 300,
        "is_minor": False
    }

    result = aggregator.add_major_stop(event)

    assert len(result) == 1
    assert result[0]["shift"] == "A"
    assert result[0]["duration_minutes"] == 5

    shift_record = aggregator.get_shift_record(
        "M001",
        datetime(2026, 12, 10, 10, 0)
    )

    assert shift_record["major_stop_minutes"] == 5
    
    
    

def test_data_gap_split_across_shifts():
    aggregator = ShiftAggregator()

    event = {
        "machine_id": "M001",
        "start_ts": datetime(2026, 12, 10, 13, 50),
        "end_ts": datetime(2026, 12, 10, 14, 10),
        "duration_s": 1200,
        "status": "closed"
    }

    result = aggregator.add_data_gap(event)

    assert len(result) == 2

    assert result[0]["shift"] == "A"
    assert result[0]["duration_minutes"] == 10

    assert result[1]["shift"] == "B"
    assert result[1]["duration_minutes"] == 10

    assert aggregator.shift_data[
        ("M001", datetime(2026, 12, 10).date(), "A")
    ]["gap_minutes"] == 10

    assert aggregator.shift_data[
        ("M001", datetime(2026, 12, 10).date(), "B")
    ]["gap_minutes"] == 10



def test_calculate_shift_oee():
    aggregator = ShiftAggregator()

    shift_date = datetime(2026, 12, 10).date()

    record = aggregator.get_shift_record(
        "M001",
        datetime(2026, 12, 10, 10, 0)
    )

    record["total_count"] = 360
    record["good_count"] = 340
    record["planned_stop_minutes"] = 30
    record["major_stop_minutes"] = 50
    record["gap_minutes"] = 10

    result = aggregator.calculate_shift_oee(
        "M001",
        shift_date,
        "A"
    )

    assert result["planned_production_time"] == 440
    assert result["run_time"] == 390

    assert result["availability"] == 88.6
    assert result["performance"] == 92.3
    assert result["quality"] == 94.4
    assert result["oee"] == 77.3



def test_get_all_oee_reports():
    aggregator = ShiftAggregator()

    # Create M001 Shift A record
    record1 = aggregator.get_shift_record(
        "M001",
        datetime(2026, 12, 10, 10, 0)
    )
    record1["total_count"] = 100
    record1["good_count"] = 90

    # Create M002 Shift A record
    record2 = aggregator.get_shift_record(
        "M002",
        datetime(2026, 12, 10, 11, 0)
    )
    record2["total_count"] = 200
    record2["good_count"] = 180

    reports = aggregator.get_all_oee_reports()

    assert len(reports) == 2

    machine_ids = [report["machine_id"] for report in reports]

    assert "M001" in machine_ids
    assert "M002" in machine_ids

    for report in reports:
        assert "availability" in report
        assert "performance" in report
        assert "quality" in report
        assert "oee" in report


def test_major_stop_split_across_shifts():

    aggregator = ShiftAggregator()

    event = {
        "machine_id": "M001",
        "start_ts": datetime(2026, 12, 12, 13, 50),
        "end_ts": datetime(2026, 12, 12, 14, 10),
        "duration_s": 1200,
        "is_minor": False
    }

    result = aggregator.add_major_stop(event)

    assert len(result) == 2

    assert result[0]["shift"] == "A"
    assert result[0]["duration_minutes"] == 10

    assert result[1]["shift"] == "B"
    assert result[1]["duration_minutes"] == 10

    shift_a = aggregator.shift_data[
        ("M001", datetime(2026, 12, 12).date(), "A")
    ]

    shift_b = aggregator.shift_data[
        ("M001", datetime(2026, 12, 12).date(), "B")
    ]

    assert shift_a["major_stop_minutes"] == 10
    assert shift_b["major_stop_minutes"] == 10


