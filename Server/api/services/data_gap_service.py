
from api.extensions import db
from api.models import MachineReading, DataGap


def detect_data_gaps():
    if DataGap.query.first() is not None:
        return {"message": "Data Gap events already exist. Detection skipped."}
    readings = MachineReading.query.order_by(
        MachineReading.machine_id.asc(),
        MachineReading.ts.asc()
    ).all()

    previous_readings = {}

    for reading in readings:

        machine_id = reading.machine_id
        previous = previous_readings.get(machine_id)

        if previous is None:
            previous_readings[machine_id] = reading
            continue

        time_difference = (
            reading.ts - previous.ts
        ).total_seconds()

        # Detect missing readings
        if time_difference > 1:

            existing = DataGap.query.filter_by(
                machine_id=machine_id,
                start_ts=previous.ts,
                end_ts=reading.ts
            ).first()

            if existing is None:

                gap = DataGap(
                    machine_id=machine_id,
                    start_ts=previous.ts,
                    end_ts=reading.ts,
                    status="detected"
                )

                db.session.add(gap)

        previous_readings[machine_id] = reading

    db.session.commit()

    return {"message": "Data gap detection completed"}


    
def get_all_data_gaps():

    gaps = DataGap.query.order_by(
        DataGap.start_ts.desc()
    ).all()

    result = []

    for gap in gaps:
        duration = None

        if gap.end_ts:
            duration = int(
                (gap.end_ts - gap.start_ts).total_seconds()
            )

        result.append({
            "gap_id": gap.gap_id,
            "machine_id": gap.machine_id,
            "start_ts": gap.start_ts.isoformat(),
            "end_ts": gap.end_ts.isoformat() if gap.end_ts else None,
            "duration_s": duration,
            "status": gap.status
        })

    return result
