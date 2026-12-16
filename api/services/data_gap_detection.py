from datetime import timedelta

from flask import current_app

from api.extensions import db
from api.models import DataGap


def detect_data_gap(machine_id, previous_ts, current_ts):

    expected_interval = current_app.config[
        "SAMPLE_INTERVAL_SECONDS"
    ]

    missing_seconds = int(
        (current_ts - previous_ts).total_seconds()
    ) - expected_interval

    # A gap must be at least 60 seconds
    if missing_seconds < 60:
        return

    gap_start = previous_ts + timedelta(
        seconds=expected_interval
    )

    gap_end = current_ts

    data_gap = DataGap(
        machine_id=machine_id,
        start_ts=gap_start,
        end_ts=gap_end,
        status="unknown"
    )

    db.session.add(data_gap)

    return data_gap