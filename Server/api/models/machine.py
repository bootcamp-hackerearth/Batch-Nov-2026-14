from api import db


class Machine(db.Model):
    __tablename__ = "machine"

    machine_id = db.Column(db.String(50), primary_key=True)
    line_id = db.Column(db.String(50), nullable=False)
    ideal_cycle_s = db.Column(db.Numeric(8, 2), nullable=False)