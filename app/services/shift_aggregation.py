
from datetime import datetime, timedelta

from flask import has_app_context

from app import db
from app.models import ShiftProduction
from app.services.shift_management import get_shift_info
from app.services.oee_calculation import calculate_oee
from app.machine_config import MACHINE_CONFIG


class ShiftAggregator:

    def __init__(self):
        self.shift_data = {}

    def get_shift_record(self, machine_id, timestamp):

        shift_info = get_shift_info(timestamp)

        shift = shift_info["shift"]
        shift_date = shift_info["shift_date"]

        key = (machine_id, shift_date, shift)

        if key not in self.shift_data:

            existing_record = None

            # Load existing shift record from MySQL
            if has_app_context():

                existing_record = ShiftProduction.query.filter_by(
                    machine_id=machine_id,
                    shift_date=shift_date,
                    shift=shift
                ).first()

            if existing_record:

                self.shift_data[key] = {
                    "machine_id": machine_id,
                    "shift_date": shift_date,
                    "shift": shift,
                    "total_count": existing_record.total_count,
                    "rejected_count": existing_record.rejected_count,
                    "good_count": existing_record.good_count,
                    "planned_stop_minutes": existing_record.planned_stop_minutes,
                    "major_stop_minutes": existing_record.major_stop_minutes,
                    "gap_minutes": existing_record.gap_minutes
                }

            else:

                self.shift_data[key] = {
                    "machine_id": machine_id,
                    "shift_date": shift_date,
                    "shift": shift,
                    "total_count": 0,
                    "rejected_count": 0,
                    "good_count": 0,
                    "planned_stop_minutes": 0,
                    "major_stop_minutes": 0,
                    "gap_minutes": 0
                }

        return self.shift_data[key]

    def save_to_database(self):

        for record in self.shift_data.values():

            existing_record = ShiftProduction.query.filter_by(
                machine_id=record["machine_id"],
                shift_date=record["shift_date"],
                shift=record["shift"]
            ).first()

            if existing_record is None:

                existing_record = ShiftProduction(
                    machine_id=record["machine_id"],
                    shift_date=record["shift_date"],
                    shift=record["shift"]
                )

                db.session.add(existing_record)

            existing_record.total_count = record["total_count"]
            existing_record.rejected_count = record["rejected_count"]
            existing_record.good_count = record["good_count"]
            existing_record.planned_stop_minutes = record["planned_stop_minutes"]
            existing_record.major_stop_minutes = record["major_stop_minutes"]
            existing_record.gap_minutes = record["gap_minutes"]

    def process_reading(self, reading, counter_result):

        machine_id = reading["machine_id"]
        timestamp = datetime.fromisoformat(reading["ts"])

        shift_result = self.get_shift_record(machine_id, timestamp)

        shift_result["total_count"] += counter_result["production"]
        shift_result["rejected_count"] += counter_result["rejected_production"]
        shift_result["good_count"] += counter_result["good_production"]

        return shift_result

    def add_planned_stop(self, event):

        results = self.split_duration_by_shift(
            event["machine_id"],
            event["start_ts"],
            event["end_ts"]
        )

        for item in results:

            shift_record = self.get_shift_record(
                event["machine_id"], item["segment_start"]
            )

            shift_record["planned_stop_minutes"] += item["duration_minutes"]

        return results

    def add_major_stop(self, event):

        if event["duration_s"] < 300:
            return None

        results = self.split_duration_by_shift(
            event["machine_id"],
            event["start_ts"],
            event["end_ts"]
        )

        for item in results:

            shift_record = self.get_shift_record(
                event["machine_id"], item["segment_start"]
            )

            shift_record["major_stop_minutes"] += item["duration_minutes"]

        return results

    def add_data_gap(self, event):

        results = self.split_duration_by_shift(
            event["machine_id"],
            event["start_ts"],
            event["end_ts"]
        )

        for item in results:

            shift_record = self.get_shift_record(
                event["machine_id"], item["segment_start"]
            )

            shift_record["gap_minutes"] += item["duration_minutes"]

        return results

    def calculate_shift_oee(self, machine_id, shift_date, shift):

        key = (machine_id, shift_date, shift)

        if key not in self.shift_data:
            raise ValueError("Shift record not found")

        record = self.shift_data[key]

        if record["total_count"] <= 0:
            raise ValueError("No production data available")

        if machine_id not in MACHINE_CONFIG:
            raise ValueError("Machine configuration not found")

        ideal_cycle_s = MACHINE_CONFIG[machine_id]["ideal_cycle_s"]

        oee_result = calculate_oee(
            shift_minutes=480,
            planned_stop_minutes=record["planned_stop_minutes"],
            major_stop_minutes=record["major_stop_minutes"],
            ideal_cycle_s=ideal_cycle_s,
            total_count=record["total_count"],
            good_count=record["good_count"],
            gap_minutes=record["gap_minutes"]
        )

        return {
            "machine_id": machine_id,
            "shift_date": shift_date,
            "shift": shift,
            **oee_result
        }

    def split_duration_by_shift(self, machine_id, start_time, end_time):

        results = []
        current_time = start_time

        while current_time < end_time:

            hour = current_time.hour

            if hour < 6:

                next_boundary = current_time.replace(
                    hour=6, minute=0, second=0, microsecond=0
                )

            elif hour < 14:

                next_boundary = current_time.replace(
                    hour=14, minute=0, second=0, microsecond=0
                )

            elif hour < 22:

                next_boundary = current_time.replace(
                    hour=22, minute=0, second=0, microsecond=0
                )

            else:

                next_boundary = (
                    current_time.replace(
                        hour=6, minute=0, second=0, microsecond=0
                    ) + timedelta(days=1)
                )

            segment_end = min(end_time, next_boundary)

            duration_minutes = (
                segment_end - current_time
            ).total_seconds() / 60

            shift_record = self.get_shift_record(
                machine_id, current_time
            )

            results.append({
                "machine_id": machine_id,
                "shift": shift_record["shift"],
                "shift_date": shift_record["shift_date"],
                "segment_start": current_time,
                "segment_end": segment_end,
                "duration_minutes": duration_minutes
            })

            current_time = segment_end

        return results

    def get_all_oee_reports(
        self,
        machine_id=None,
        from_date=None,
        to_date=None
    ):

        # Load persisted shift records from MySQL
        if has_app_context():

            query = ShiftProduction.query

            if machine_id:
                query = query.filter_by(machine_id=machine_id)

            if from_date:
                query = query.filter(
                    ShiftProduction.shift_date >= from_date
                )

            if to_date:
                query = query.filter(
                    ShiftProduction.shift_date <= to_date
                )

            database_records = query.all()

            for record in database_records:

                key = (
                    record.machine_id,
                    record.shift_date,
                    record.shift
                )

                self.shift_data[key] = {
                    "machine_id": record.machine_id,
                    "shift_date": record.shift_date,
                    "shift": record.shift,
                    "total_count": record.total_count,
                    "rejected_count": record.rejected_count,
                    "good_count": record.good_count,
                    "planned_stop_minutes": record.planned_stop_minutes,
                    "major_stop_minutes": record.major_stop_minutes,
                    "gap_minutes": record.gap_minutes
                }

        reports = []

        for key in self.shift_data:

            current_machine_id, shift_date, shift = key

            if machine_id and current_machine_id != machine_id:
                continue

            if from_date and shift_date < from_date:
                continue

            if to_date and shift_date > to_date:
                continue

            record = self.shift_data[key]

            if record["total_count"] <= 0:
                continue

            report = self.calculate_shift_oee(
                current_machine_id,
                shift_date,
                shift
            )

            reports.append(report)

        return reports

    def display_oee_reports(self):

        reports = self.get_all_oee_reports()

        if not reports:
            print("No OEE reports available.")
            return

        print("\n========== OEE REPORTS ==========")

        for report in reports:

            print(f"\nMachine ID : {report['machine_id']}")
            print(f"Date       : {report['shift_date']}")
            print(f"Shift      : {report['shift']}")
            print(f"Availability: {report['availability']}%")
            print(f"Performance : {report['performance']}%")
            print(f"Quality     : {report['quality']}%")
            print(f"OEE         : {report['oee']}%")
            print("-" * 35)
