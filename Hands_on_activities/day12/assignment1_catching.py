
"""Day 12 Assignment 1: Catching exceptions and the full structure.

Run with: python assignment1_catching.py
"""

from collections.abc import Callable
from functools import wraps
from pathlib import Path
from typing import TypeVar

T = TypeVar("T")


def demonstrate_everyday_exceptions() -> None:
    """Raise and catch six common exception types."""
    examples: list[tuple[str, Callable[[], object], type[Exception]]] = [
        ("ValueError", lambda: int("not-a-number"), ValueError),
        ("TypeError", lambda: len(42), TypeError),
        ("KeyError", lambda: {"name": "Sid"}["missing"], KeyError),
        ("IndexError", lambda: [10, 20][9], IndexError),
        ("AttributeError", lambda: "hello".append("!"), AttributeError),
        (
            "FileNotFoundError",
            lambda: Path("missing_file.txt").read_text(encoding="utf-8"),
            FileNotFoundError,
        ),
    ]

    for expected_name, operation, exception_type in examples:
        try:
            operation()
        except exception_type as error:
            print(f"{expected_name}: {error}")

    # LookupError is the parent of KeyError and IndexError.
    operations = [
        lambda: {"name": "Sid"}["missing"],
        lambda: [10, 20][9],
    ]

    for operation in operations:
        try:
            operation()
        except LookupError as error:
            print(f"LookupError caught both: {error}")


def safe_load(path: str) -> list[int]:
    """Load integers from a file and handle corrupt data."""
    file = open(path, "r", encoding="utf-8")

    try:
        scores = [
            int(line.strip())
            for line in file
            if line.strip()
        ]

    except ValueError as error:
        print(f"corrupt file: {error}")
        return []

    else:
        print(f"{len(scores)} scores loaded")
        return scores

    finally:
        file.close()
        print("closed")


def retry(times: int) -> Callable:
    """Retry a function when it returns an empty list."""
    if times < 1:
        raise ValueError("times must be at least 1")

    def decorate(function: Callable[..., T]) -> Callable[..., T]:
        """Create a retry wrapper."""
        @wraps(function)
        def wrapper(*args: object, **kwargs: object) -> T:
            """Execute the function up to the specified number of times."""
            result: T

            for attempt in range(times):
                result = function(*args, **kwargs)

                if result != [] or attempt == times - 1:
                    return result

                print(f"Retrying ({attempt + 2}/{times})...")

            return result

        return wrapper

    return decorate


def main() -> None:
    """Demonstrate all Assignment 1 requirements."""
    demonstrate_everyday_exceptions()

    # Create sample files.
    Path("good.txt").write_text(
        "92\n55\n78\n",
        encoding="utf-8"
    )

    Path("corrupt.txt").write_text(
        "92\nnot-a-score\n78\n",
        encoding="utf-8"
    )

    print("\n--- Good file ---")
    print(safe_load("good.txt"))

    print("\n--- Corrupt file ---")
    print(safe_load("corrupt.txt"))

    print("\n--- Missing file ---")

    # FileNotFoundError is allowed to propagate from safe_load.
    # The caller decides how to handle a missing file.
    try:
        safe_load("missing.txt")
    except FileNotFoundError as error:
        print(f"Caller handled missing file: {error}")

    # Stretch: Retry up to three times if safe_load returns [].
    @retry(times=3)
    def load_corrupt_file() -> list[int]:
        """Load the intentionally corrupt sample file."""
        return safe_load("corrupt.txt")

    print("\n--- Retry demonstration ---")
    load_corrupt_file()

    # Reflection:
    # If success-path code is placed inside try, a ValueError raised by
    # that code may accidentally be treated as corrupt input.
    # else keeps success-only processing outside the exception handler.


if __name__ == "__main__":
    main()
