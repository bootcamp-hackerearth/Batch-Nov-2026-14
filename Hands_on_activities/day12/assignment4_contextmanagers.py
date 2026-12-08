
"""Day 12 Assignment 4: Context managers.

Run with: python assignment4_contextmanagers.py
"""

from collections.abc import Iterator
from contextlib import contextmanager, suppress
from time import perf_counter
from typing import Any


class StopwatchCM:
    """Measure the execution time of a with-block."""

    def __init__(self, label: str) -> None:
        """Initialize the stopwatch."""
        self.label = label
        self.start = 0.0
        self.elapsed = 0.0

    def __enter__(self) -> "StopwatchCM":
        """Record the start time and return the stopwatch."""
        self.start = perf_counter()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: Any,
    ) -> bool:
        """Calculate elapsed time and report success or failure."""
        self.elapsed = perf_counter() - self.start

        status = (
            "FAILED"
            if exc_type is not None
            else "ok"
        )

        print(
            f"{self.label}: "
            f"{self.elapsed:.4f}s [{status}]"
        )

        # False means exceptions must continue propagating.
        return False


class TransactionCM:
    """Simulate transaction begin, commit, and rollback."""

    def __enter__(self) -> "TransactionCM":
        """Start the transaction."""
        print("BEGIN")
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: Any,
    ) -> bool:
        """Commit on success or roll back on failure."""
        if exc_type is None:
            print("COMMIT")
        else:
            print(
                f"ROLLBACK ({exc_type.__name__})"
            )

        # Do not suppress the original exception.
        return False


@contextmanager
def stopwatch(label: str) -> Iterator[None]:
    """Create a generator-based stopwatch."""
    start = perf_counter()

    try:
        yield

    finally:
        elapsed = perf_counter() - start

        print(
            f"{label}: {elapsed:.4f}s [teardown]"
        )


@contextmanager
def stopwatch_with_result(
    results: dict[str, float],
) -> Iterator[dict[str, float]]:
    """Yield a dictionary and store elapsed time during teardown."""
    start = perf_counter()

    try:
        yield results

    finally:
        results["elapsed"] = perf_counter() - start


def demonstrate_transaction() -> None:
    """Demonstrate successful and failed transactions."""

    print("--- Successful transaction ---")

    with TransactionCM():
        print("Updating account records...")

    print("\n--- Failed transaction ---")

    try:
        with TransactionCM():
            raise ValueError(
                "invalid transaction data"
            )

    except ValueError as error:
        print(
            f"Outer handler received: "
            f"{type(error).__name__}: {error}"
        )


def demonstrate_suppress() -> None:
    """Compare try/except/pass with contextlib.suppress."""

    settings = {
        "theme": "dark",
        "language": "en",
    }

    print("--- Original try/except/pass version ---")

    for key in ("theme", "font_size", "language"):
        try:
            settings.pop(key)

        except KeyError:
            pass

    settings = {
        "theme": "dark",
        "language": "en",
    }

    print("\n--- contextlib.suppress version ---")

    for key in ("theme", "font_size", "language"):
        with suppress(KeyError):
            settings.pop(key)

    print(f"Remaining settings: {settings}")


def main() -> None:
    """Demonstrate all Assignment 4 requirements."""

    print("--- Class stopwatch: clean run ---")

    with StopwatchCM("class clean") as stopwatch_instance:
        sum(range(100000))

    print(
        f"Stored elapsed: "
        f"{stopwatch_instance.elapsed:.4f}s"
    )

    print("\n--- Class stopwatch: failed run ---")

    try:
        with StopwatchCM("class failed"):
            raise RuntimeError(
                "demonstration error"
            )

    except RuntimeError as error:
        print(f"Outer handler received: {error}")

    demonstrate_transaction()

    print("\n--- Generator stopwatch: clean run ---")

    with stopwatch("generator clean"):
        sum(range(100000))

    print("\n--- Generator stopwatch: failed run ---")

    try:
        with stopwatch("generator failed"):
            raise ValueError(
                "demonstration error"
            )

    except ValueError as error:
        print(f"Outer handler received: {error}")

    # Assignment experiment:
    # If try/finally is removed around yield, an exception inside
    # the with-block can skip the teardown code.
    #
    # Rule: Always protect teardown with try/finally around yield.

    demonstrate_suppress()

    print("\n--- Stretch: Stopwatch result dictionary ---")

    results: dict[str, float] = {}

    with stopwatch_with_result(results) as timing:
        sum(range(100000))

    print(
        f"Elapsed from yielded dictionary: "
        f"{timing['elapsed']:.4f}s"
    )

    # Reflection:
    # Suppressing a missing optional setting can be legitimate.
    # Suppressing a transaction failure would be dangerous because
    # the caller might believe the transaction succeeded.
    #
    # Desugaring:
    # manager = StopwatchCM("t")
    # s = manager.__enter__()
    # try:
    #     ... with-block ...
    # finally:
    #     manager.__exit__(exception_type, exception_value, traceback)


if __name__ == "__main__":
    main()
