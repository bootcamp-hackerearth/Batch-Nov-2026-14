
from datetime import datetime
import time
import json


machines = {
    "M001": {
        "state": "RUN",
        "total_count": 100,
        "rejected_count": 0,
        "scenario": [
            ("RUN", 10),
            ("STOP", 5)
        ],
        "step": 0,
        "elapsed": 0
    },

    "M002": {
        "state": "RUN",
        "total_count": 150,
        "rejected_count": 0,
        "scenario": [
            ("RUN", 15),
            ("PLANNED_STOP", 5)
        ],
        "step": 0,
        "elapsed": 0
    },

    "M003": {
        "state": "RUN",
        "total_count": 200,
        "rejected_count": 0
    }
}


def generate_machine_data():

    machine_data = []

    current_time = datetime.now().isoformat(timespec="seconds")

    for machine_id, details in machines.items():

        if details["state"] == "RUN":

            details["total_count"] += 1

            # Simulate one rejected part for every 10 parts
            if details["total_count"] % 10 == 0:
                details["rejected_count"] += 1

        data = {
            "machine_id": machine_id,
            "ts": current_time,
            "state": details["state"],
            "total_count": details["total_count"],
            "rejected_count": details["rejected_count"]
        }

        machine_data.append(data)
        

        """ RUN completion: step changes from 0 to 1.
            STOP completion: step changes from 1 to 0.
            New cycle: RUN starts again with elapsed = 0. 
            step selects the scenario, while elapsed counts how long the current scenario has been running."""
        if "scenario" in details:

            details["elapsed"] += 1

            current_state, duration = details["scenario"][details["step"]]

            if details["elapsed"] >= duration:

                details["step"] = (
                    details["step"] + 1
                ) % len(details["scenario"])

                details["state"] = details["scenario"][details["step"]][0]

                details["elapsed"] = 0

    return machine_data


if __name__ == "__main__":

    try:
        while True:

            data = generate_machine_data()

            print(json.dumps(data, indent=4))
            print("-" * 40)

            time.sleep(1)

    except KeyboardInterrupt:
        print("\nSimulator stopped.")
