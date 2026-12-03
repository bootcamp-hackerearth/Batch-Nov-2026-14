
import time
from datetime import datetime

from src.models.machine_reading import MachineReading


class SimulatorService:
    def __init__(self, machine_service):
        self.machine_service = machine_service
        self.part_counts = {}

    def collect_readings(self, duration_seconds=10):
        readings = []

        for machine_id in self.machine_service.machines:
            self.part_counts.setdefault(machine_id, 0)

        print("\nStarting machine data collection...")

        for second in range(duration_seconds):
            for machine_id, machine in self.machine_service.machines.items():

                state = machine.status

                if state == "RUN":
                    self.part_counts[machine_id] += 1

                reading = MachineReading(
                    machine_id=machine_id,
                    state=state,
                    part_count=self.part_counts[machine_id],
                    timestamp=datetime.now()
                )

                readings.append(reading)

                print(
                    f"{machine_id} | {state} | "
                    f"Parts: {self.part_counts[machine_id]}"
                )

            if second < duration_seconds - 1:
                time.sleep(1)

        print("\nData collection completed!")
        return readings
