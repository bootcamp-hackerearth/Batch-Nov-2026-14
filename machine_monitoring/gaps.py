from datetime import datetime
from .config import SAMPLE_INTERVAL_SECONDS, GAP_ALERT_MINUTES
from .models import DataGap

def detect_data_gaps(readings: list[dict]) -> list[DataGap]:
    data_gaps = []
    machine_readings: dict[str, list[dict]] = {}
    
    for reading in readings:
        machine_id = reading["machine_id"]

        if machine_id not in machine_readings:
            machine_readings[machine_id] = []

        machine_readings[machine_id].append(reading)

    for machine_id, records in machine_readings.items():
        records.sort(key=lambda record: record["ts"])

        for index in range(1, len(records)):
            previous_ts = datetime.fromisoformat(
                records[index - 1]["ts"]
            )

            current_ts = datetime.fromisoformat(
                records[index]["ts"]
            )

            missing_seconds = int(
                (current_ts - previous_ts).total_seconds()
            ) - SAMPLE_INTERVAL_SECONDS

            if missing_seconds >= 60:
                gap_start = datetime.fromtimestamp(
                    previous_ts.timestamp() + SAMPLE_INTERVAL_SECONDS,
                    tz=previous_ts.tzinfo
                )

                gap_end = current_ts

                alert = missing_seconds >= GAP_ALERT_MINUTES * 60

                data_gap = DataGap(
                    machine_id=machine_id,
                    start_ts=gap_start,
                    end_ts=gap_end,
                    duration_s=missing_seconds,
                    alert=alert
                )

                data_gaps.append(data_gap)

    return data_gaps
