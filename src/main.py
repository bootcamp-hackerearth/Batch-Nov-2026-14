
from src.services.machine_service import MachineService
from src.services.data_service import DataService
from src.services.simulator_service import SimulatorService


# Initialize services
machine_service = MachineService()
data_service = DataService()
collected_readings = []

# Register sample machines
machine_service.register_machine("Cutting Machine")
machine_service.register_machine("Drilling Machine")
machine_service.register_machine("Welding Machine")

# Initialize simulator
simulator = SimulatorService(machine_service)


def main():
    while True:
        print("\n========== MACHINE MONITORING SYSTEM ==========")
        print("1. Display All Machines")
        print("2. Start Machine")
        print("3. Stop Machine")
        print("4. Collect Machine Data")
        print("5. Save Machine Data")
        print("0. Exit")

        choice = input("\nEnter your choice: ")

        try:
            if choice == "1":
                machine_service.display_all_machines()

            elif choice == "2":
                machine_id = input("Enter Machine ID: ")
                machine_service.start_machine(machine_id)
                print("Machine started successfully!")

            elif choice == "3":
                machine_id = input("Enter Machine ID: ")
                machine_service.stop_machine(machine_id)
                print("Machine stopped successfully!")

            elif choice == "4":
                readings = simulator.collect_readings(10)
                collected_readings.extend(readings)

                print(f"\nTotal readings collected: {len(readings)}")

            elif choice == "5":
                data = data_service.serialize_machines(
                    machine_service.machines
                )
                data_service.save_data(data)
                print("Machine data saved successfully!")
                data_service.save_readings(collected_readings)
                print("Machine readings saved successfully!")

            elif choice == "0":
                print("Exiting Machine Monitoring System...")
                break

            else:
                print("Invalid choice. Try again!")

        except Exception as error:
            print("Error:", error)


if __name__ == "__main__":
    main()
