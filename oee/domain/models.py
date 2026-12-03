from dataclasses import dataclass

@dataclass
class Record:
    record_id: str
    machine_id: str


@dataclass
class Machine:
    machine_id: str
    machine_name: str
    location: str
    status: str

    def display_details(self):
        print(f"Machine ID: {self.machine_id}")
        print(f"Machine Name: {self.machine_name}")
        print(f"Location: {self.location}")
        print(f"Status: {self.status}")

""" machine = Machine("M001", "CNC Machine 1", "Line A", "running")

print(machine)
print(repr(machine))

another = Machine("M001", "CNC Machine 1", "Line A", "running")
print(machine == another)
 """


#internal code of repr
""" def __repr__(self):
    return (
        f"Machine(machine_id={self.machine_id!r}, "
        f"machine_name={self.machine_name!r}, "
        f"location={self.location!r}, "
        f"status={self.status!r})"
    ) """


@dataclass
class ProductionRecord(Record):
    shift: str
    total_count: int
    good_count: int
    rejected_count: int


@dataclass
class DowntimeRecord(Record):
    shift: str
    duration_minutes: int
    reason: str
    stop_type: str