from __future__ import annotations

import logging
import os
import re

from dotenv import load_dotenv

from gradebook.parsing import parse_line

# Load configuration from .env (which is ignored by git via `.env` entry in day13/.gitignore)
load_dotenv()

DATA_DIR: str = os.environ.get("DATA_DIR", "data")
LOG_LEVEL_NAME: str = os.environ.get("LOG_LEVEL", "INFO").upper()

ID_PATTERN: re.Pattern[str] = re.compile(r"^T-\d{4}$")
ID_FIND_PATTERN: re.Pattern[str] = re.compile(r"\bT-(\d{4})\b")


def configure_logging(level_name: str) -> logging.Logger:
    """Configure root/app logger with console at configured/INFO level and run.log at DEBUG."""
    configured_level = getattr(logging, level_name, logging.INFO)

    logger = logging.getLogger("day13.config_logging")
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()
    logger.propagate = False

    console_handler = logging.StreamHandler()
    console_handler.setLevel(configured_level)
    console_fmt = logging.Formatter("%(asctime)s %(levelname)-8s %(name)s: %(message)s")
    console_handler.setFormatter(console_fmt)

    # Stretch: include %(funcName)s and %(lineno)d in the file formatter
    file_handler = logging.FileHandler("run.log", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_fmt = logging.Formatter(
        "%(asctime)s %(levelname)-8s %(name)s [%(funcName)s:%(lineno)d]: %(message)s"
    )
    file_handler.setFormatter(file_fmt)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger


log = configure_logging(LOG_LEVEL_NAME)


def is_valid_id(tid: str) -> bool:
    """Validate that a trainee ID matches T-#### exactly."""
    return ID_PATTERN.match(tid) is not None


def extract_ids(text: str) -> list[str]:
    """Extract all T-#### IDs from free text."""
    return [m.group(0) for m in ID_FIND_PATTERN.finditer(text)]


def redact(text: str) -> str:
    """Replace every T-#### ID with 'T-****' using a capturing group."""
    return ID_FIND_PATTERN.sub(r"T-****", text)


def run_demo() -> None:
    test_ids = ["T-1041", "T-9", "XT-1041", "T-10411"]
    for tid in test_ids:
        log.info("is_valid_id(%r) -> %s", tid, is_valid_id(tid))

    sample = "T-1041 passed, T-2210 failed"
    log.info("Extracted IDs: %s", extract_ids(sample))
    log.info("Redacted text: %s", redact(sample))

    # Emit one message at each of the 5 logging levels
    log.debug("DEBUG diagnostic: DATA_DIR=%s", DATA_DIR)
    log.info("INFO heartbeat: validation suite running")
    log.warning("WARNING notice: legacy ID format detected in archive")
    log.error("ERROR alert: simulated non-fatal validation mismatch")
    log.critical("CRITICAL status: simulated threshold breach")

    # Planted parsing failure recorded with log.exception while program continues
    try:
        parse_line("alice-92")
    except ValueError:
        log.exception("Planted parsing failure captured; continuing execution")

    log.info("Program completed cleanly after exception.")

