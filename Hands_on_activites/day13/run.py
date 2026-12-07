from __future__ import annotations

import logging

# Curated public face import from gradebook/__init__.py
from gradebook import grade, parse_line, passing

# Demonstration of the three import forms:
# 1. `import module` -> Best when accessing multiple items or avoiding name collisions.
import gradebook.grading

# 2. `from module import name` -> Best for a few frequently used, unambiguous names.
from gradebook.parsing import PASS_MARK

# 3. `import module as alias` -> Best for shortening long module paths or resolving naming clashes.
import gradebook.parsing as gb_parsing

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
)
log = logging.getLogger(__name__)


def main() -> None:
    raw_entries = ["alice: 92", "bob: 55"]
    records = [parse_line(entry) for entry in raw_entries]

    formatted = " | ".join(
        f"{name}: {score} ({grade(score)})" for name, score in records
    )
    log.info("Results --> %s", formatted)
    log.info(
        "Pass mark is %d (via module import: %s); passing count: %d",
        PASS_MARK,
        gb_parsing.PASS_MARK,
        len(passing(records)),
    )
    log.info("Direct module check for 65: %s", gradebook.grading.grade(65))


# Shadowing Trap Explanation:
# Python searches `sys.path` starting with the script's current directory (`""`) BEFORE the standard library.
# If a file named `json.py` sits next to `run.py`, `import json` loads the local file instead of Python's built-in
# `json` module, causing `AttributeError: module 'json' has no attribute 'loads'` (and breaking stdlib/requests imports).

if __name__ == "__main__":
    main()

# Reflection:
# `__init__.py` runs automatically the very first time any part of the package is imported. If `__init__.py` performs
# slow work (such as network requests, database connections, or heavy file I/O) or triggers side effects, every script
# or test importing even a single constant from the package pays that startup cost and risks unexpected crashes.