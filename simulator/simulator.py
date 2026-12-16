
from datetime import datetime
import time
import requests


API_URL = "http://127.0.0.1:5000/api/v1/ingest/states"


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

        # Update simulation scenario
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


def send_to_api(machine_data):

    try:
        response = requests.post(
            API_URL,
            json=machine_data,
            timeout=5
        )

        response.raise_for_status()

        print("Data sent successfully")
        print(response.json())

    except requests.exceptions.RequestException as error:
        print("Failed to send machine data:", error)


if __name__ == "__main__":

    try:
        while True:

            data = generate_machine_data()

            send_to_api(data)

            print("-" * 40)

            time.sleep(1)

    except KeyboardInterrupt:
        print("\nSimulator stopped.")
