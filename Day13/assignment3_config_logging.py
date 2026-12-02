import logging
import os
import re
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
DATA_DIR = Path(os.environ.get("DATA_DIR", "data"))
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()

ID_PATTERN = re.compile(r"^T-\d{4}$")

logger = logging.getLogger(__name__)
logger.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))
formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

file_handler = logging.FileHandler(BASE_DIR / "run.log", encoding="utf-8")
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)

logger.addHandler(console_handler)
logger.addHandler(file_handler)
logger.propagate = False

# .env is listed in this folder's .gitignore.


def is_valid_id(tid: str) -> bool:
    return ID_PATTERN.fullmatch(tid) is not None


def extract_ids(text: str) -> list[str]:
    return re.findall(r"T-\d{4}", text)


def redact(text: str) -> str:
    return re.sub(r"(T-)\d{4}", r"\1****", text)


def main() -> None:
    DATA_DIR.mkdir(exist_ok=True)

    for trainee_id in ("T-1041", "T-9", "XT-1041", "T-10411"):
        logger.info("%s: %s", trainee_id, is_valid_id(trainee_id))

    sample = "T-1041 passed, T-2210 failed"
    logger.info("IDs: %s", extract_ids(sample))
    logger.info("Redacted: %s", redact(sample))

    logger.debug("Debug message")
    logger.info("Info message")
    logger.warning("Warning message")
    logger.error("Error message")
    logger.critical("Critical message")

    try:
        int("not-a-number")
    except ValueError:
        logger.exception("Parsing failed")

    logger.info("Program continued")


if __name__ == "__main__":
    main()


# REFLECTION: The file handler keeps a record of events when nobody is watching the console. logger.exception records the traceback to help find the failure.
