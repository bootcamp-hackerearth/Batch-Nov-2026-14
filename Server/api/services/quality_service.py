
import random

from api.extensions import db
from api.models import MachineReading, QualityReading


def calculate_quality():

    readings = MachineReading.query.order_by(
        MachineReading.machine_id.asc(),
        MachineReading.ts.asc()
    ).all()

    if not readings:
        return {"message": "No machine readings found"}

    previous_counts = {}
    quality_data = {}

    for reading in readings:

        machine_id = reading.machine_id
        current_count = reading.total_count

        if machine_id not in previous_counts:
            previous_counts[machine_id] = current_count
            continue

        previous_count = previous_counts[machine_id]

        if current_count < previous_count:
            produced = current_count
        else:
            produced = current_count - previous_count

        previous_counts[machine_id] = current_count

        if produced == 0:
            continue

        rejected = sum(
            1 for _ in range(produced)
            if random.random() < 0.05
        )

        good = produced - rejected

        if machine_id not in quality_data:
            quality_data[machine_id] = {
                "total_inspected": 0,
                "good_count": 0,
                "rejected_count": 0
            }

        quality_data[machine_id]["total_inspected"] += produced
        quality_data[machine_id]["good_count"] += good
        quality_data[machine_id]["rejected_count"] += rejected

    try:
        for machine_id, data in quality_data.items():

            quality = QualityReading.query.filter_by(
                machine_id=machine_id
            ).first()

            if quality:
                quality.ts = readings[-1].ts
                quality.total_inspected = data["total_inspected"]
                quality.good_count = data["good_count"]
                quality.rejected_count = data["rejected_count"]

            else:
                quality = QualityReading(
                    machine_id=machine_id,
                    ts=readings[-1].ts,
                    total_inspected=data["total_inspected"],
                    good_count=data["good_count"],
                    rejected_count=data["rejected_count"]
                )

                db.session.add(quality)

        db.session.commit()

        return {
            "message": "Quality calculation completed",
            "results": quality_data
        }

    except Exception:
        db.session.rollback()
        raise

def get_quality_data():

    quality_records = QualityReading.query.order_by(
        QualityReading.machine_id.asc()
    ).all()

    result = []

    for quality in quality_records:
        result.append({
            "machine_id": quality.machine_id,
            "ts": quality.ts.isoformat(),
            "total_inspected": quality.total_inspected,
            "good_count": quality.good_count,
            "rejected_count": quality.rejected_count
        })

    return result