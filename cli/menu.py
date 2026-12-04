
from .machine_views import view_machines, view_production_records
from .stop_views import view_stop_records, classify_stop_records
from .oee_views import view_machine_oee, view_shift_oee
from .data_views import view_data_gaps, view_counter_events


def display_menu():
    while True:
        print("\n==============================================")
        print("       MFG-CP-02 MACHINE MONITORING")
        print("==============================================")
        print("1. View Machines")
        print("2. View Production Records")
        print("3. View Stop Records")
        print("4. Calculate Machine OEE")
        print("5. Classify Major Stops")
        print("6. Calculate Shift OEE")
        print("7. View Data Gaps")
        print("8. View Counter Reset Events")
        print("9. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            view_machines()

        elif choice == "2":
            view_production_records()

        elif choice == "3":
            view_stop_records()

        elif choice == "4":
            view_machine_oee()

        elif choice == "5":
            classify_stop_records()

        elif choice == "6":
            view_shift_oee()

        elif choice == "7":
            view_data_gaps()

        elif choice == "8":
            view_counter_events()

        elif choice == "9":
            print("\nExiting application. Goodbye!")
            break

        else:
            print("\nInvalid choice. Please try again.")
