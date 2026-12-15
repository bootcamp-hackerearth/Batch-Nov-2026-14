from app import create_app
from services.sim_service import reset_data

if __name__ == "__main__":
    with create_app().app_context():
        reset_data()
        print("all readings, stops, gaps, alerts and OEE rows deleted (machines kept)")