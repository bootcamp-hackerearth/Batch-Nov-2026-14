import random
from datetime import datetime, timedelta, timezone

from .config import MACHINE_CONFIGS, SIMULATION_SEED
from .models import Machine, MachineStateTS
from .storage import load_json, save_json


SIMULATION_DURATION_SECONDS = 3600


def generate_initial_data():
    machines_file = "machines.json"
    readings_file = "machine_readings.json"

    existing_machines = load_json(machines_file)
    existing_readings = load_json(readings_file)

    if existing_machines is not None and existing_readings is not None:
        return

    random.seed(SIMULATION_SEED)

    end_time = datetime.now(timezone.utc).replace(microsecond=0)

    start_time = end_time - timedelta(
        seconds=SIMULATION_DURATION_SECONDS - 1
    )

    machines_data = []
    readings_data = []

    for machine_config in MACHINE_CONFIGS:
        machine = Machine(
            machine_id=machine_config["machine_id"],
            line_id=machine_config["line_id"],
            ideal_cycle_s=machine_config["ideal_cycle_s"]
        )

        machines_data.append({
            "machine_id": machine.machine_id,
            "line_id": machine.line_id,
            "ideal_cycle_s": machine.ideal_cycle_s
        })

        total_count = 0
        good_count = 0
        running_seconds = 0
        current_state = "RUN"
        remaining_seconds = 0

        for second in range(SIMULATION_DURATION_SECONDS):

            if remaining_seconds > 0:
                remaining_seconds -= 1
            else:
                current_state = "RUN"
                chance = random.randint(1, 1000)

                if chance == 1:
                    current_state = "STOP"
                    remaining_seconds = random.randint(30, 120) - 1

                elif 2 <= chance <= 5:
                    current_state = "STOP"
                    remaining_seconds = random.randint(300, 420) - 1

                elif chance == 6:
                    current_state = "PLANNED_STOP"
                    remaining_seconds = 299

                elif chance == 7:
                    current_state = "OFF"
                    remaining_seconds = 59

            if current_state == "RUN":
                running_seconds += 1

                if running_seconds >= machine.ideal_cycle_s:
                    total_count += 1

                    if random.randint(1, 100) <= 95:
                        good_count += 1

                    running_seconds = 0

            timestamp = start_time + timedelta(seconds=second)

            reading = MachineStateTS(
                machine_id=machine.machine_id,
                ts=timestamp,
                state=current_state,
                total_count=total_count,
                good_count=good_count
            )

            readings_data.append({
                "machine_id": reading.machine_id,
                "ts": reading.ts.isoformat(),
                "state": reading.state,
                "total_count": reading.total_count,
                "good_count": reading.good_count
            })

    save_json(machines_file, machines_data)
    save_json(readings_file, readings_data)