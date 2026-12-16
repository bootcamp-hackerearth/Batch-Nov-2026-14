
from app import db


class MachineReading(db.Model):

    __tablename__ = "machine_readings"

    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    machine_id = db.Column(
        db.String(10),
        db.ForeignKey("machines.machine_id"),
        nullable=False
    )

    timestamp = db.Column(
        db.DateTime,
        nullable=False
    )

    state = db.Column(
        db.String(20),
        nullable=False
    )

    total_count = db.Column(
        db.Integer,
        nullable=False
    )

    rejected_count = db.Column(
        db.Integer,
        nullable=False
    )
