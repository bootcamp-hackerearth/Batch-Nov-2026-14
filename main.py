
from src import (
    detect_stops,
    display_stops,
    detect_data_gaps,
    display_data_gaps,
    calculate_total_production,
    collect_machine_data,
    calculate_oee,
    display_production,
    display_oee
)

FILENAME = "./data/Machine_Data.csv"

def info():
    print("\n" + "=" * 45)
    print("       MACHINE DATA MONITORING SYSTEM")
    print("=" * 45)
    print("1. Stop Detection")
    print("2. Production / Parts Report")
    print("3. Data Gap Detection")
    print("4. OEE Report")
    print("5. Exit")
    print("=" * 45)


def main():
    info()
    while True:

        try:
            choice = input(">>> ")

            if choice == "1":
                results = detect_stops(FILENAME)
                display_stops(results)

            elif choice == "2":
                results = calculate_total_production(FILENAME)
                display_production(results)

            elif choice == "3":
                results = detect_data_gaps(FILENAME)
                display_data_gaps(results)

            elif choice == "4":
                machine_data = collect_machine_data(FILENAME)
                results = calculate_oee(machine_data)
                display_oee(results)

            elif choice == "5":
                print("\nExiting Machine Monitoring System!")
                break

            else:
                print("Invalid choice! Please enter a number between 1 and 5\n")

        except FileNotFoundError as e:
            print(f"Error: {e}")
        except ValueError as e:
            print(f"Invalid data: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()
