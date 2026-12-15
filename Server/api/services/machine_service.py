
from api.models import Machine
from api.models import MachineReading

def get_all_machines():
    machines = Machine.query.all()

    result = []

    for machine in machines:
        result.append({
            "machine_id": machine.machine_id,
            "line_id": machine.line_id,
            "ideal_cycle_s": float(machine.ideal_cycle_s),
        })

    return result


def get_all_readings():
    readings = MachineReading.query.order_by(
        MachineReading.machine_id.asc(),
        MachineReading.ts.asc()
        
    ).all()

    result = []

    for reading in readings:
        result.append({
            "machine_id": reading.machine_id,
            "ts": reading.ts.isoformat(),
            "state": reading.state,
            "total_count": reading.total_count
        })

    return result
