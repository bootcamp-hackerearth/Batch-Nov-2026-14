
"""Day 12 Assignment 3: A custom bank exception hierarchy.

Run with: python assignment3_hierarchy.py
"""


class BankError(Exception):
    """Base class for all bank-related exceptions."""

    def to_response(self) -> dict[str, str]:
        """Return an API-friendly error response."""
        return {
            "error": type(self).__name__,
            "message": str(self),
        }


class InsufficientFundsError(BankError):
    """Raised when an account has insufficient balance."""

    def __init__(self, balance: float, requested: float) -> None:
        """Store available and requested amounts."""
        self.balance = balance
        self.requested = requested

        super().__init__(
            f"insufficient funds: balance {balance}, "
            f"requested {requested}"
        )


class InvalidAccountError(BankError):
    """Raised when an account ID does not exist."""

    def __init__(self, account_id: str) -> None:
        """Store the unknown account ID."""
        self.account_id = account_id

        super().__init__(
            f"unknown account {account_id!r}"
        )


class DailyLimitError(BankError):
    """Raised when a transfer exceeds the daily limit."""

    def __init__(self, limit: float) -> None:
        """Store the maximum permitted transfer amount."""
        self.limit = limit

        super().__init__(
            f"transfer exceeds daily limit of {limit}"
        )


class AccountDataError(BankError):
    """Raised when account data cannot be parsed."""


def transfer(
    accounts: dict[str, float],
    src: str,
    dst: str,
    amount: float,
) -> None:
    """Transfer money between two accounts after validation."""

    if src not in accounts:
        raise InvalidAccountError(src)

    if dst not in accounts:
        raise InvalidAccountError(dst)

    if amount > 25000:
        raise DailyLimitError(25000)

    if amount <= 0:
        raise ValueError(
            f"transfer amount must be positive; got {amount}"
        )

    if accounts[src] < amount:
        raise InsufficientFundsError(
            accounts[src],
            amount,
        )

    accounts[src] -= amount
    accounts[dst] += amount


def load_accounts(text: str) -> dict[str, float]:
    """Parse id:balance lines and translate parsing errors."""
    accounts: dict[str, float] = {}

    for line in text.splitlines():
        if not line.strip():
            continue

        try:
            account_id, raw_balance = line.split(":")

            accounts[account_id.strip()] = float(
                raw_balance.strip()
            )

        except (ValueError, IndexError) as error:
            raise AccountDataError(
                f"invalid account data line: {line!r}"
            ) from error

    return accounts


def demonstrate_transfer_errors(
    accounts: dict[str, float],
) -> None:
    """Demonstrate specific and family-level exception handling."""

    # Specific exception handling.
    try:
        transfer(accounts, "A1", "A2", 500.0)

    except InsufficientFundsError as error:
        print(
            f"Insufficient funds: "
            f"balance={error.balance}, "
            f"requested={error.requested}"
        )

    # Parent exception handling.
    try:
        transfer(accounts, "A1", "XX", 500.0)

    except BankError as error:
        print(
            f"Bank family catch: "
            f"{type(error).__name__}: {error}"
        )


def main() -> None:
    """Demonstrate bank operations and custom exceptions."""

    accounts = {
        "A1": 300.0,
        "A2": 100.0,
        "A3": 50.0,
    }

    print("--- Valid transfer ---")

    transfer(accounts, "A1", "A2", 100.0)
    print(accounts)

    print("\n--- Insufficient funds and invalid account ---")

    demonstrate_transfer_errors(accounts)

    print("\n--- Daily limit ---")

    try:
        transfer(accounts, "A1", "A2", 30000.0)

    except DailyLimitError as error:
        print(f"{type(error).__name__}: {error}")

    print("\n--- Good account data ---")

    good_data = "A1:500.50\nA2:1200"

    print(load_accounts(good_data))

    print("\n--- Corrupt account data ---")

    bad_data = "A1:500.50\nbroken-row"

    try:
        load_accounts(bad_data)

    except BankError as error:
        print(
            f"Family catch: "
            f"{type(error).__name__}: {error}"
        )

        if error.__cause__ is not None:
            print(
                f"Underlying cause: "
                f"{type(error.__cause__).__name__}: "
                f"{error.__cause__}"
            )

        print(f"API response: {error.to_response()}")

    # Stretch: Suggested HTTP status mapping:
    # InvalidAccountError -> 404
    # DailyLimitError -> 422
    # InsufficientFundsError -> 422
    # AccountDataError -> 400

    # Reflection:
    # A shared BankError parent allows future code to catch
    # every bank-related error without knowing every child class.


if __name__ == "__main__":
    main()
