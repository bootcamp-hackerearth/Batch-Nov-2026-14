import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()

DB_PASSWORD = os.getenv("DB_PASSWORD")
ENCODED_PASSWORD = quote_plus(DB_PASSWORD)

DATABASE_URL = (
    f"mysql+pymysql://root:{ENCODED_PASSWORD}@localhost:3306/machine_oee_monitoring"
)