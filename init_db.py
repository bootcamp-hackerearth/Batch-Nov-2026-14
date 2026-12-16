from app import create_app, db
from app.models import Machine, MachineReading
from app.machine_config import MACHINE_CONFIG


app = create_app()

with app.app_context():

    # Create database tables
    db.create_all()

    # Insert configured machines
    for machine_id, details in MACHINE_CONFIG.items():

        existing_machine = db.session.get(
            Machine,
            machine_id
        )

        if existing_machine is None:

            machine = Machine(
                machine_id=machine_id,
                ideal_cycle_s=details["ideal_cycle_s"]
            )

            db.session.add(machine)

    db.session.commit()

    print("Machine table created successfully")

    machines = Machine.query.all()

    for machine in machines:
        print(machine.to_dict())
