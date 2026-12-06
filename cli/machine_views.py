from machine_monitoring.storage import load_json
from .validation import validate_machine_id

def view_machines():
    machines = load_json("machines.json", [])

    if not machines:
        print("\nNo machine records found.")
        return

    print("\n========== MACHINES ==========")

    for machine in machines:
        print(f"\nMachine ID: {machine['machine_id']}")
        print(f"Line ID: {machine['line_id']}")
        print(f"Ideal Cycle Time: {machine['ideal_cycle_s']} seconds")


def view_production_records():
    readings = load_json("machine_readings.json", [])

    if not readings:
        print("\nNo production records found.")
        return

    machine_id = input("\nEnter Machine ID: ").strip().upper()

    if not validate_machine_id(machine_id):
        return

    machine_readings = [
        reading for reading in readings
        if reading["machine_id"] == machine_id
    ]

    if not machine_readings:
        print("\nNo records found for this machine.")
        return

    machine_readings.sort(key=lambda reading: reading["ts"])

    print(f"\nTotal records: {len(machine_readings)}")
    print("\nShowing the latest 10 records:")

    for reading in machine_readings[-10:]:
        print(
            f"Timestamp: {reading['ts']} | "
            f"State: {reading['state']} | "
            f"Total Count: {reading['total_count']}"
        )