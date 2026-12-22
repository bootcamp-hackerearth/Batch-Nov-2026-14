from app import create_app
from crud import MachineRepo
from extensions import db
from flask_migrate import upgrade
import models  # noqa: F401


def main():
    app = create_app()
    with app.app_context():
        upgrade(directory="migrations")
        MachineRepo().seed_defaults()
        print("tables:", sorted(db.metadata.tables))
        print("machines:", sorted(m.machine_id for m in MachineRepo().find()))


if __name__ == "__main__":
    main()