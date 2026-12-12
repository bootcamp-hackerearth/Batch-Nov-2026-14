from api.extensions import db
from datetime import datetime, timezone


class MachineReading(db.Model):
    __tablename__ = "machine_readings"

    id = db.Column(db.Integer, primary_key=True)
    machine_id = db.Column(db.Integer, db.ForeignKey("machines.id"), nullable=False)
    timestamp = db.Column(db.DateTime(timezone=True), nullable=False)
    machine_state = db.Column(db.String(20), nullable=False)
    total_count = db.Column(db.Integer, default=0)
    good_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    machine = db.relationship("Machine", backref="readings")