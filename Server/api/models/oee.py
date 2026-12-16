
from api.extensions import db


class Oee(db.Model):
    __tablename__ = "oee"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    machine_id = db.Column(
        db.String(50),
        db.ForeignKey("machine.machine_id"),
        nullable=False
    )

    total_count = db.Column(db.Integer, nullable=False, default=0)
    good_count = db.Column(db.Integer, nullable=False, default=0)

    availability = db.Column(db.Float, nullable=False, default=0)
    performance = db.Column(db.Float, nullable=False, default=0)
    quality = db.Column(db.Float, nullable=False, default=0)
    oee = db.Column(db.Float, nullable=False, default=0)

    calculated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=db.func.current_timestamp()
    )

    machine = db.relationship("Machine", backref="oee_records")
