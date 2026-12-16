
from app import db


class Machine(db.Model):

    __tablename__ = "machines"

    machine_id = db.Column(
        db.String(10),
        primary_key=True
    )

    ideal_cycle_s = db.Column(
        db.Integer,
        nullable=False
    )

    def to_dict(self):

        return {
            "machine_id": self.machine_id,
            "ideal_cycle_s": self.ideal_cycle_s
        }
