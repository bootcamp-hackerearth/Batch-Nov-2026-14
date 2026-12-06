from machine_monitoring.storage import load_json

def validate_machine_id(machine_id: str) -> bool:
    machines = load_json("machines.json", [])

    valid_ids = {
        machine["machine_id"].upper()
        for machine in machines
    }

    machine_id = machine_id.strip().upper()

    if machine_id not in valid_ids:
        print("\nInvalid Machine ID.")
        print(f"Available Machine IDs: {', '.join(sorted(valid_ids))}")
        return False

    return True