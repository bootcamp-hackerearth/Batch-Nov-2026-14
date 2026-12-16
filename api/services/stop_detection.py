from api.extensions import db
from api.models import StopEvent
from flask import current_app


def process_stop_transition(
    machine_id,
    previous_state,
    current_state,
    timestamp
):
    # Machine changes from RUN to STOP
    if previous_state == "RUN" and current_state == "STOP":

        stop_event = StopEvent(
            machine_id=machine_id,
            start_ts=timestamp
        )

        db.session.add(stop_event)

    # Machine changes from STOP back to RUN
    elif previous_state == "STOP" and current_state == "RUN":

        stop_event = StopEvent.query.filter_by(
            machine_id=machine_id,
            end_ts=None
        ).order_by(
            StopEvent.start_ts.desc()
        ).first()

        if stop_event is not None:

            duration = int(
                (timestamp - stop_event.start_ts).total_seconds()
            )

            stop_event.end_ts = timestamp
            stop_event.duration_s = duration

            stop_event.is_minor = (
                duration < current_app.config["MINOR_STOP_SECONDS"]
            )