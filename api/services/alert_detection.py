from datetime import datetime, timedelta, timezone

from flask import current_app

from api.models import Machine, MachineStateTS, DataGap


def format_timestamp(value):
    if value is None:
        return None

    return value.isoformat() + "Z"


def get_data_gap_alerts():

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    alert_minutes = current_app.config.get(
        "GAP_ALERT_MINUTES", 10
    )

    alert_seconds = alert_minutes * 60

    alerts = []

    # Check recorded data gaps
    gaps = DataGap.query.all()

    for gap in gaps:

        duration = (
            gap.end_ts - gap.start_ts
        ).total_seconds()

        if duration >= alert_seconds:

            alerts.append({
                "type": "data_gap",
                "source": "recorded_gap",
                "machine_id": gap.machine_id,
                "gap_id": gap.gap_id,
                "start_ts": format_timestamp(gap.start_ts),
                "end_ts": format_timestamp(gap.end_ts),
                "duration_minutes": round(duration / 60, 2),
                "status": gap.status
            })

    # Check machines that have stopped sending readings
    machines = Machine.query.all()

    for machine in machines:

        latest_reading = MachineStateTS.query.filter_by(
            machine_id=machine.machine_id
        ).order_by(
            MachineStateTS.ts.desc()
        ).first()

        if latest_reading is None:
            continue

        silence_duration = (
            now - latest_reading.ts
        ).total_seconds()

        if silence_duration >= alert_seconds:

            alerts.append({
                "type": "data_gap",
                "source": "silence",
                "machine_id": machine.machine_id,
                "gap_id": None,
                "start_ts": format_timestamp(latest_reading.ts),
                "end_ts": None,
                "last_message_ts": format_timestamp(
                    latest_reading.ts
                ),
                "duration_minutes": round(
                    silence_duration / 60, 2
                ),
                "status": "unknown"
            })

    return alerts