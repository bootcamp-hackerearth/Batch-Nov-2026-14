"""Day 5 Assignment 3: while loops, break, continue, and retry logic."""

import time
from collections.abc import Callable
from typing import Any


def collect_scores(batch_name: str) -> list[int]:
    """Collect valid scores until the user enters 'done'.

    Args:
        batch_name: Batch name displayed in each prompt.

    Returns:
        The scores entered by the user, each between 0 and 100.
    """
    scores: list[int] = []

    while True:
        raw = input(f"Enter score for {batch_name} (or 'done'): ").strip()

        if raw.lower() == "done":
            break

        try:
            score = int(raw)
        except ValueError:
            print(f"  '{raw}' is not a valid integer.")
            continue

        if not 0 <= score <= 100:
            print(f"  {score} is out of range. Enter a value between 0 and 100.")
            continue

        scores.append(score)

    print(f"Collected {len(scores)} scores for {batch_name}.")
    return scores


def classify_and_count(data: list[Any]) -> dict[str, int]:
    """Count valid numeric values in high, medium, and low categories.

    Args:
        data: Values to classify. None, non-numbers, and negatives are skipped.

    Returns:
        Counts for high, medium, low, and skipped values.
    """
    counts = {"high": 0, "medium": 0, "low": 0, "skipped": 0}

    for item in data:
        if item is None or isinstance(item, bool) or not isinstance(item, (int, float)):
            counts["skipped"] += 1
            continue
        if item < 0:
            counts["skipped"] += 1
            continue

        if item >= 80:
            counts["high"] += 1
        elif item >= 60:
            counts["medium"] += 1
        else:
            counts["low"] += 1

    return counts


def retry(
    operation: Callable[[], Any],
    max_attempts: int = 3,
    base_delay: float = 1.0,
    catch: tuple[type[BaseException], ...] = (Exception,),
) -> Any:
    """Retry an operation with exponential backoff until it succeeds.

    Args:
        operation: Zero-argument callable to execute.
        max_attempts: Maximum number of attempts; must be at least one.
        base_delay: Initial delay in seconds, multiplied by powers of two.
        catch: Exception types that should trigger another attempt.

    Returns:
        The value returned by operation after a successful attempt.

    Raises:
        ValueError: If max_attempts is less than one or base_delay is negative.
        Exception: Re-raises the last caught exception after all attempts fail.
    """
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")
    if base_delay < 0:
        raise ValueError("base_delay cannot be negative")

    attempt = 0
    last_error: BaseException | None = None

    while attempt < max_attempts:
        attempt += 1
        try:
            result = operation()
            break
        except catch as error:
            last_error = error
            delay = base_delay * (2 ** (attempt - 1))
            print(
                f"Attempt {attempt} failed: {error}. "
                f"Retrying in {delay:.1f}s..."
            )
            if attempt < max_attempts:
                time.sleep(delay)
    else:
        if last_error is not None:
            raise last_error
        raise RuntimeError("Operation failed without a captured exception")

    return result


def main() -> None:
    """Run sample checks for Assignment 3 without interactive input."""
    print(
        "Classification:",
        classify_and_count([92, 75, 42, None, "bad", -3, 80]),
    )

    attempts = 0

    def sample_operation() -> str:
        """Succeed on the third call to demonstrate retry."""
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise RuntimeError("temporary failure")
        return "Operation succeeded"

    print("Retry result:", retry(sample_operation, max_attempts=3, base_delay=0))


if __name__ == "__main__":
    main()


# Reflection:
# break means stop the entire loop, like leaving a queue once your turn is done.
# continue means skip only the current item, like skipping a damaged item on a
# checklist and moving on to inspect the next item.
