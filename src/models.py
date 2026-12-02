
class Machine:

    def __init__(self, machine_id, ideal_cycle_time=1):
        self.machine_id = machine_id
        self.machine_state = "RUN"
        self.part_count = 0
        self.ideal_cycle_time = ideal_cycle_time
        self.running_seconds = 0

        self.active_event = None
        self.remaining_seconds = 0

    def produce(self):
        if self.machine_state == "RUN":
            self.running_seconds += 1

            if self.running_seconds >= self.ideal_cycle_time:
                self.part_count += 1
                self.running_seconds = 0

    def reset_counter(self):
        self.part_count = 0

    def get_data(self, timestamp):
        return {
            "machine_id": self.machine_id,
            "timestamp": timestamp,
            "machine_state": self.machine_state,
            "part_count": self.part_count
        }
