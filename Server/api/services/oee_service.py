
from api.extensions import db

from api.models import (
    Machine,
    MachineReading,
    StopEvent,
    DataGap,
    QualityReading,
    Oee
)


def calculate_oee():

    machines = Machine.query.all()
    results = []

    try:
        for machine in machines:

            machine_id = machine.machine_id

            readings = MachineReading.query.filter_by(
                machine_id=machine_id
            ).order_by(MachineReading.ts.asc()).all()

            if len(readings) < 2:
                continue

            # Calculate total production
            previous_count = readings[0].total_count
            total_count = 0

            for reading in readings[1:]:

                current_count = reading.total_count

                if current_count < previous_count:
                    produced = current_count
                else:
                    produced = current_count - previous_count

                total_count += produced
                previous_count = current_count

            # Calculate total time
            planned_seconds = (
                readings[-1].ts - readings[0].ts
            ).total_seconds()

            # Calculate data gaps
            gaps = DataGap.query.filter_by(
                machine_id=machine_id
            ).all()

            gap_seconds = sum(
                (gap.end_ts - gap.start_ts).total_seconds()
                for gap in gaps
                if gap.end_ts is not None
            )

            # Calculate major stops
            stops = StopEvent.query.filter_by(
                machine_id=machine_id
            ).all()

            major_stop_seconds = sum(
                stop.duration_s
                for stop in stops
                if stop.duration_s is not None
                and stop.duration_s >= 300
            )

            planned_production_seconds = max(
                0,
                planned_seconds - gap_seconds
            )

            run_seconds = max(
                0,
                planned_production_seconds - major_stop_seconds
            )

            # Availability
            availability = (
                run_seconds / planned_production_seconds
                if planned_production_seconds > 0 else 0
            )

            # Performance
            ideal_cycle = float(machine.ideal_cycle_s)

            performance = (
                (ideal_cycle * total_count) / run_seconds
                if run_seconds > 0 else 0
            )

            # Quality
            quality_record = QualityReading.query.filter_by(
                machine_id=machine_id
            ).order_by(QualityReading.ts.desc()).first()

            good_count = (
                quality_record.good_count
                if quality_record else 0
            )

            inspected = (
                quality_record.total_inspected
                if quality_record else 0
            )

            quality = (
                good_count / inspected
                if inspected > 0 else 0
            )

            # OEE
            oee_value = availability * performance * quality

            # Save OEE result
            oee_record = Oee(
                machine_id=machine_id,
                total_count=total_count,
                good_count=good_count,
                availability=round(availability * 100, 2),
                performance=round(performance * 100, 2),
                quality=round(quality * 100, 2),
                oee=round(oee_value * 100, 2)
            )

            db.session.add(oee_record)

            results.append({
                "machine_id": machine_id,
                "total_count": total_count,
                "good_count": good_count,
                "availability": round(availability * 100, 2),
                "performance": round(performance * 100, 2),
                "quality": round(quality * 100, 2),
                "oee": round(oee_value * 100, 2)
            })

        db.session.commit()

        return {
            "message": "OEE calculated for all machines",
            "results": results
        }

    except Exception:
        db.session.rollback()
        raise


def get_all_oee():
    machines = Oee.query.order_by(
        Oee.machine_id.asc(),
        Oee.calculated_at.desc()
    ).all()

    latest_records = {}

    for record in machines:
        if record.machine_id not in latest_records:
            latest_records[record.machine_id] = record

    return [
        {
            "machine_id": record.machine_id,
            "total_count": record.total_count,
            "good_count": record.good_count,
            "availability": record.availability,
            "performance": record.performance,
            "quality": record.quality,
            "oee": record.oee,
            "calculated_at": record.calculated_at.isoformat()
        }
        for record in latest_records.values()
    ]


def get_oee_by_machine(machine_id):
    record = Oee.query.filter_by(
        machine_id=machine_id
    ).order_by(
        Oee.calculated_at.desc()
    ).first()

    if record is None:
        return None

    return {
        "machine_id": record.machine_id,
        "total_count": record.total_count,
        "good_count": record.good_count,
        "availability": record.availability,
        "performance": record.performance,
        "quality": record.quality,
        "oee": record.oee,
        "calculated_at": record.calculated_at.isoformat()
    }