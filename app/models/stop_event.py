
from app import db


class StopEvent(db.Model):

    __tablename__ = "stop_events"

    stop_id = db.Column(db.String(36), primary_key=True)

    machine_id = db.Column(
        db.String(10),
        db.ForeignKey("machines.machine_id"),
        nullable=False
    )

    start_ts = db.Column(db.DateTime, nullable=False)
    end_ts = db.Column(db.DateTime, nullable=False)

    duration_s = db.Column(db.Integer, nullable=False)
    is_minor = db.Column(db.Boolean, nullable=False)

    category = db.Column(db.String(30), nullable=True)
    reason_code = db.Column(db.String(100), nullable=True)
    classified_by = db.Column(db.String(100), nullable=True)
    classified_at = db.Column(db.DateTime, nullable=True)

    def to_dict(self):

        return {
            "stop_id": self.stop_id,
            "machine_id": self.machine_id,
            "start_ts": self.start_ts.isoformat(),
            "end_ts": self.end_ts.isoformat(),
            "duration_s": self.duration_s,
            "is_minor": self.is_minor,
            "category": self.category,
            "reason_code": self.reason_code,
            "classified_by": self.classified_by,
            "classified_at": (
                self.classified_at.isoformat()
                if self.classified_at else None
            )
        }
