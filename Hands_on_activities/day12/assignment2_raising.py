
"""Day 12 Assignment 2: Raising and chaining exceptions.

Run with: python assignment2_raising.py
"""

from collections.abc import Callable
from functools import wraps
from typing import Any, TypeVar

F = TypeVar("F", bound=Callable[..., Any])


def set_percentage(value: float) -> float:
    """Validate and return a percentage between 0 and 100."""
    if not 0 <= value <= 100:
        raise ValueError(
            f"percentage must be between 0 and 100; got {value}"
        )

    return value


def withdraw(balance: float, amount: float) -> float:
    """Withdraw money after validating the amount and balance."""
    if amount < 0:
        raise ValueError(
            f"withdrawal amount cannot be negative; got {amount}"
        )

    if amount > balance:
        raise ValueError(
            f"insufficient funds: balance {balance}, requested {amount}"
        )

    return balance - amount


def parse_config(text: str) -> dict[str, str]:
    """Parse key=value lines and chain parsing errors."""
    config: dict[str, str] = {}

    for line in text.splitlines():
        if not line.strip():
            continue

        try:
            key, value = line.split("=", maxsplit=1)

            key = key.strip()
            value = value.strip()

            if not key:
                raise ValueError("key cannot be empty")

            config[key] = value

        except ValueError as error:
            raise RuntimeError(
                f"config line invalid: {line}"
            ) from error

    return config


def parse_config_quiet(text: str) -> dict[str, str]:
    """Parse configuration while suppressing the original error."""
    config: dict[str, str] = {}

    for line in text.splitlines():
        if not line.strip():
            continue

        try:
            key, value = line.split("=", maxsplit=1)

            if not key.strip():
                raise ValueError("key cannot be empty")

            config[key.strip()] = value.strip()

        except ValueError:
            raise RuntimeError(
                f"config line invalid: {line}"
            ) from None

    return config


def audit(function: F) -> F:
    """Print the failing function name and re-raise its exception."""
    @wraps(function)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        """Execute a function while preserving its original exception."""
        try:
            return function(*args, **kwargs)

        except Exception:
            print(f"FAILED in {function.__name__}")
            raise

    return wrapper  # type: ignore[return-value]


@audit
def divide_values(left: float, right: float) -> float:
    """Divide two numbers."""
    return left / right


def demonstrate_handler_order() -> None:
    """Demonstrate incorrect and correct exception handler ordering."""
    print("\n--- Incorrect handler ordering ---")

    try:
        int("abc")

    except Exception:
        print("Parent Exception handler executed.")

    except ValueError:
        # This handler is unreachable because Exception comes first.
        print("This will never run.")

    print("\n--- Correct handler ordering ---")

    try:
        int("abc")

    except ValueError:
        print("Specific ValueError handler executed first.")

    except Exception:
        print("Fallback Exception handler.")


def main() -> None:
    """Demonstrate raising, chaining, and re-raising."""

    print("--- Percentage validation ---")

    for value in (85.5, 120.0):
        try:
            print(set_percentage(value))

        except ValueError as error:
            print(f"ValueError: {error}")

    print("\n--- Withdraw demonstration ---")

    cases = [
        (100.0, 30.0),
        (100.0, -5.0),
        (100.0, 250.0),
    ]

    for balance, amount in cases:
        try:
            print(
                f"Remaining balance: {withdraw(balance, amount)}"
            )

        except ValueError as error:
            print(f"ValueError: {error}")

    print("\n--- Chained config error ---")

    try:
        parse_config("host=localhost\nbroken-line")

    except RuntimeError as error:
        print(
            f"Original cause: "
            f"{type(error.__cause__).__name__}: {error.__cause__}"
        )
        print(f"New exception: {type(error).__name__}: {error}")

        # Traceback relationship:
        # ValueError: not enough values to unpack
        # RuntimeError: config line invalid: broken-line

    print("\n--- Quiet config error ---")

    try:
        parse_config_quiet("broken-line")

    except RuntimeError as error:
        print(f"{type(error).__name__}: {error}")

        # from None hides the original exception.
        # Use from e when the original cause is useful for debugging.

    print("\n--- Audit decorator and bare raise ---")

    try:
        divide_values(10.0, 0.0)

    except ZeroDivisionError as error:
        print(
            f"Caller received original "
            f"{type(error).__name__}: {error}"
        )

    demonstrate_handler_order()

    # Reflection:
    # Using from None everywhere can hide the original parsing problem.
    # During debugging, the original ValueError may help identify
    # whether the problem was incorrect input or a programming mistake.


if __name__ == "__main__":
    main()
