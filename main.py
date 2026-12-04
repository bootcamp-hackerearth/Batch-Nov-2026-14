
from machine_monitoring.record_generation import (
    generate_stop_records,
    generate_data_quality_records
)
from cli.menu import display_menu


def main():
    generate_stop_records()
    generate_data_quality_records()

    display_menu()


if __name__ == "__main__":
    main()
