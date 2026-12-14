
import uuid
from api.extensions import db


class DataGap(db.Model):
    __tablename__ = "data_gap"

    gap_id = db.Column(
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
    status = db.Column(db.String(20), nullable=False, default="unknown")

    machine = db.relationship("Machine", backref="data_gaps")
