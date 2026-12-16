
from api.extensions import db
from api.models import MachineReading, StopEvent


def detect_all_stops():
    if StopEvent.query.first() is not None:
        return {"message": "Stop events already exist. Detection skipped."}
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

        # RUN -> STOP: create stop event
        if previous.state == "RUN" and reading.state != "RUN":

            existing = StopEvent.query.filter_by(
                machine_id=machine_id,
                start_ts=reading.ts
            ).first()

            if existing is None:
                stop = StopEvent(
                    machine_id=machine_id,
                    start_ts=reading.ts
                )
                db.session.add(stop)

        # STOP -> RUN: close stop event
        elif previous.state != "RUN" and reading.state == "RUN":

            stop = StopEvent.query.filter_by(
                machine_id=machine_id,
                end_ts=None
            ).order_by(StopEvent.start_ts.desc()).first()

            if stop:
                stop.end_ts = reading.ts
                stop.duration_s = int(
                    (reading.ts - stop.start_ts).total_seconds()
                )
                stop.is_minor = stop.duration_s < 300

        previous_readings[machine_id] = reading

    db.session.commit()

    return {"message": "Stop detection completed"}



def get_all_stops():

    stops = StopEvent.query.order_by(
        StopEvent.start_ts.desc()
    ).all()

    result = []

    for stop in stops:
        if not stop.end_ts:
            continue
        result.append({
            "stop_id": stop.stop_id,
            "machine_id": stop.machine_id,
            "start_ts": stop.start_ts.isoformat(),
            "end_ts": stop.end_ts.isoformat() if stop.end_ts else None,
            "duration_s": stop.duration_s,
            "is_minor": stop.is_minor,
            "category": stop.category,
            "reason_code": stop.reason_code
        })

    return result

def classify_stop(stop_id, category, reason_code, classified_by):

    stop = db.session.get(StopEvent, stop_id)

    if stop is None:
        return None

    stop.category = category
    stop.reason_code = reason_code
    stop.classified_by = classified_by

    db.session.commit()

    return {
        "message": "Stop classified successfully",
        "stop_id": stop.stop_id,
        "category": stop.category,
        "reason_code": stop.reason_code,
        "classified_by": stop.classified_by
    }