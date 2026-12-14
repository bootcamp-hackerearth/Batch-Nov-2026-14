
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

    start_ts = db.Column(db.DateTime(timezone=True), nullable=False)
    end_ts = db.Column(db.DateTime(timezone=True))
    duration_s = db.Column(db.Integer)
    is_minor = db.Column(db.Boolean, nullable=False, default=False)
    category = db.Column(db.String(100))
    reason_code = db.Column(db.String(100))
    classified_by = db.Column(db.String(100))

    machine = db.relationship("Machine", backref="stop_events")
