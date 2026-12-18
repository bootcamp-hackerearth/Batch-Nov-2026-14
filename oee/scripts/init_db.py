from flask import Flask

from app.config import Settings
from crud import MachineRepo
from extensions import db


def main():
    # A minimal app on purpose: creating tables must not depend on the routes.
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = Settings().DATABASE_URL
    db.init_app(app)

    with app.app_context():
        db.create_all()
        MachineRepo().seed_defaults()
        print("tables:", sorted(db.metadata.tables))
        print("machines:", sorted(m.machine_id for m in MachineRepo().find()))


if __name__ == "__main__":
    main()