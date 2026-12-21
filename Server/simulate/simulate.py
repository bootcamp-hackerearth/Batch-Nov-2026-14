
import requests
import random
import time

from machine import Machine
from datetime import datetime, timedelta, timezone


MACHINE_API = "http://127.0.0.1:5000/api/machines"
INGEST_API = "http://127.0.0.1:5000/api/v1/ingest/states"


def get_machines():

    response = requests.get(MACHINE_API, timeout=5)
    response.raise_for_status()

    machines = []

    for data in response.json()["data"]:

        machines.append(
            Machine(
                data["machine_id"],
                float(data["ideal_cycle_s"])
            )
        )

    return machines


def simulate_machine(machine, duration_seconds):

    records = []

    current_time = datetime(2026, 12, 2, 6, 0, 0,tzinfo=timezone.utc)
    stop_periods = {
        "M001": [(60, 70), (180, 200), (400, 430)],
        "M002": [(100, 115), (250, 280), (450, 490)],
        "M003": [(80, 100), (300, 320), (500, 540)]
    }

    stops = stop_periods.get(machine.machine_id, [])
    # Simulate machine activity
    for second in range(1,duration_seconds+1):
        
        is_stopped = any(
            start <= second < end
            for start, end in stops
        )

        if is_stopped:
            machine.machine_state = "STOP"
        else:
            machine.machine_state = "RUN"
            machine.produce()
        
        # Demonstrate a counter reset on M003
        if machine.machine_id == "M003" and second == duration_seconds // 2:
            machine.reset_counter()

        # Create a 5-second data gap on M002
        if machine.machine_id == "M001":
            
            if 5 <= second < 15:
                machine.running_seconds-=1
                current_time += timedelta(seconds=1)
                continue
        if machine.machine_id == "M002":
            
            if 20 <= second < 28:
                machine.running_seconds-=1
                current_time += timedelta(seconds=1)
                continue
        if machine.machine_id == "M003":
            
            if 50 <= second < 70:
                machine.running_seconds-=1
                current_time += timedelta(seconds=1)
                continue
        # Randomly simulate individual missing records
        if random.random() > 0.01:
            
            records.append(machine.get_data(current_time))

        current_time += timedelta(seconds=1)

    return records


def send_readings(records):

    for reading in records:

        try:
            response = requests.post(
                INGEST_API,
                json=reading,
                timeout=5
            )

            response.raise_for_status()

            print(
                reading["machine_id"],
                response.json()
            )

        except requests.RequestException as error:
            print("Sending failed:", error)


def main():

    machines = get_machines()
    m_records = []
    if not machines:
        print("No machines found")
        return

    for machine in machines:

        records = simulate_machine(machine, 600)

        # send_readings(records)
        m_records.extend(records)
    send_readings(m_records)
    print("\nSimulation completed!")


if __name__ == "__main__":
    random.seed(42)
    main()
