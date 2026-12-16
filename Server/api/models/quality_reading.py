
from api.extensions import db


class QualityReading(db.Model):

    __tablename__ = "quality_reading"

    id = db.Column(db.Integer, primary_key=True)

    machine_id = db.Column(
        db.String(50),
        db.ForeignKey("machine.machine_id"),
        nullable=False
    )

    ts = db.Column(
        db.DateTime(timezone=True),
        nullable=False
    )

    total_inspected = db.Column(
        db.Integer,
        nullable=False
    )

    rejected_count = db.Column(
        db.Integer,
        nullable=False
    )

    good_count = db.Column(
        db.Integer,
        nullable=False
    )
