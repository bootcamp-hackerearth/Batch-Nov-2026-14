from oee.ingest.data_loader import load_machines, load_production, load_downtime
from oee.domain.oee import calculate_oee
from oee.utils import log_execution



#view_machines = log_execution(view_machines)
@log_execution
def view_machines():
    machines = load_machines()

    print("\n===== MACHINE DETAILS =====")

    for machine in machines:
        print(f"Machine ID: {machine['machine_id']}")
        print(f"Machine Name: {machine['machine_name']}")
        print(f"Location: {machine['location']}")
        print(f"Status: {machine['status']}")
        print("-" * 30)



@log_execution
def view_production():
    records = load_production()

    print("\n===== PRODUCTION RECORDS =====")   

    for record in records:
        print(f"Record ID: {record['record_id']}")
        print(f"Machine ID: {record['machine_id']}")
        print(f"Shift: {record['shift']}")
        print(f"Total Count: {record['total_count']}")
        print(f"Good Count: {record['good_count']}")
        print(f"Rejected Count: {record['rejected_count']}")
        print("-" * 30)


@log_execution
def view_downtime():
    records = load_downtime()

    print("\n===== DOWNTIME RECORDS =====")

    for record in records:
        print(f"Record ID: {record['record_id']}")
        print(f"Machine ID: {record['machine_id']}")
        print(f"Shift: {record['shift']}")
        print(f"Duration: {record['duration_minutes']} minutes")
        print(f"Reason: {record['reason']}")
        print(f"Stop Type: {record['stop_type']}")
        print("-" * 30)



def display_menu():
    print("\n===== MFG-CP-02 MACHINE MONITORING =====")
    print("1. View Machines")
    print("2. View Production Records")
    print("3. View Downtime Records")
    print("4. Calculate OEE")
    print("5. View Machine Report")
    print("6. Exit")



@log_execution
def calculate_machine_oee():
    production_records = load_production()
    downtime_records = load_downtime()

    print("\n===== OEE REPORT =====")

    for record in production_records:
        machine_id = record["machine_id"]

        downtime = sum(
            item["duration_minutes"]
            for item in downtime_records
            if item["machine_id"] == machine_id
        )

        try:
            result = calculate_oee(
                planned_production_min=record["planned_production_min"],
                downtime_min=downtime,
                ideal_cycle_s=record["ideal_cycle_s"],
                total_count=record["total_count"],
                good_count=record["good_count"]
            )

            print(f"\nMachine ID: {machine_id}")
            print(f"Availability: {result['availability']:.2%}")
            print(f"Performance: {result['performance']:.2%}")
            print(f"Quality: {result['quality']:.2%}")
            print(f"OEE: {result['oee']:.2%}")

        except ValueError as error:
            print(f"Machine {machine_id}: {error}")


@log_execution  
def view_machine_report():
    machines = load_machines()
    production_records = load_production()
    downtime_records = load_downtime()

    print("\n===== MACHINE-WISE REPORT =====")

    for machine in machines:
        machine_id = machine["machine_id"]

        production = next(
            (r for r in production_records if r["machine_id"] == machine_id),
            None
        )

        downtime = sum(
            r["duration_minutes"]
            for r in downtime_records
            if r["machine_id"] == machine_id
        )

        print(f"\nMachine: {machine['machine_name']} ({machine_id})")
        print(f"Status: {machine['status']}")

        if production is None:
            print("No production record available.")
            continue

        print(f"Total Production: {production['total_count']}")
        print(f"Good Production: {production['good_count']}")
        print(f"Rejected Production: {production['rejected_count']}")
        print(f"Total Downtime: {downtime} minutes")

        try:
            result = calculate_oee(
                planned_production_min=production["planned_production_min"],
                downtime_min=downtime,
                ideal_cycle_s=production["ideal_cycle_s"],
                total_count=production["total_count"],
                good_count=production["good_count"]
            )

            print(f"OEE: {result['oee']:.2%}")

        except ValueError as error:
            print(f"OEE unavailable: {error}")

        print("-" * 35)

def main():
    while True:
        display_menu()

        choice = input("Enter your choice: ")

        if choice == "1":
            view_machines()
        elif choice == "2":
            view_production()
        elif choice == "3":
            view_downtime()
        elif choice == "4":
            calculate_machine_oee()
        elif choice == "5":
            view_machine_report()
        elif choice == "6":
            print("Exiting MFG-CP-02...")
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
