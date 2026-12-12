from api.extensions import db
from datetime import datetime, timezone


class DataGap(db.Model):
    __tablename__ = "data_gaps"

    id = db.Column(db.Integer, primary_key=True)
    machine_id = db.Column(db.Integer, db.ForeignKey("machines.id"), nullable=False)
    start_time = db.Column(db.DateTime(timezone=True), nullable=False)
    end_time = db.Column(db.DateTime(timezone=True))
    duration = db.Column(db.Float)
    alert_message = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    machine = db.relationship("Machine", backref="data_gaps")