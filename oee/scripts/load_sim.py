import argparse

from app import create_app
from services.sim_service import reset_data, run_simulation


def main():
    ap = argparse.ArgumentParser(description="Load the 3-machine simulation into MySQL")
    ap.add_argument("--hours", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--no-gaps", action="store_true", help="no random missing seconds (T-08)")
    ap.add_argument("--blackout", help="e.g. M2:20 = M2 silent for 20 min from minute 10")
    ap.add_argument("--reset", action="store_true", help="clear all readings first")
    args = ap.parse_args()

    machine, minutes = (args.blackout.split(":") + ["0"])[:2] if args.blackout else (None, "0")
    app = create_app()
    with app.app_context():
        if args.reset:
            reset_data()
        print(run_simulation(hours=args.hours, seed=args.seed, blackout_machine=machine,
                             blackout_minutes=int(minutes), allow_gaps=not args.no_gaps))


if __name__ == "__main__":
    main()