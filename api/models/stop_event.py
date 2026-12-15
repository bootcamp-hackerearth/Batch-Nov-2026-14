import uuid

from api.extensions import db


class StopEvent(db.Model):

    __tablename__ = "stop_event"

    stop_id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    machine_id = db.Column(
        db.String(50),
        db.ForeignKey("machine.machine_id"),
        nullable=False
    )

    start_ts = db.Column(
        db.DateTime(timezone=True),
        nullable=False
    )

    end_ts = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    duration_s = db.Column(
        db.Integer,
        nullable=True
    )

    is_minor = db.Column(
        db.Boolean,
        nullable=True
    )

    category = db.Column(
        db.Text,
        nullable=True
    )

    reason_code = db.Column(
        db.Text,
        nullable=True
    )

    classified_by = db.Column(
        db.Text,
        nullable=True
    )