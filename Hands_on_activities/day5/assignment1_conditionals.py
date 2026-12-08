"""Day 5 Assignment 1: Conditionals, ternary expressions, and guard clauses."""


def shipping_fee(weight_kg: float, destination: str) -> float:
    """Calculate courier shipping fees based on weight and destination.

    Args:
        weight_kg: Package weight in kilograms; must be positive.
        destination: One of 'local', 'national', or 'international'.

    Returns:
        The shipping fee in rupees.

    Raises:
        ValueError: If the weight is not positive or destination is unknown.
    """
    if weight_kg <= 0:
        raise ValueError("Package weight must be greater than zero.")

    destination = destination.strip().lower()

    if destination == "local":
        fee = 50.0
    elif destination == "national":
        if weight_kg <= 5:
            fee = 80.0
        elif weight_kg <= 10:
            fee = 120.0
        else:
            fee = 180.0
    elif destination == "international":
        fee = 500.0 + (30.0 * weight_kg)
    else:
        raise ValueError(f"Unknown destination '{destination}'.")

    return fee


def signal_action(colour: str, is_emergency: bool = False) -> str:
    """Return the driving action for a traffic signal.

    Args:
        colour: Traffic signal colour.
        is_emergency: Whether an emergency vehicle is approaching.

    Returns:
        The action the driver should take.
    """
    emergency_action = "Yield to emergency vehicle" if is_emergency else None
    if emergency_action:
        return emergency_action

    actions = {
        "red": "Stop",
        "amber": "Prepare to stop",
        "green": "Go",
    }
    return actions.get(colour.strip().lower(), "Stop and assess")


def validate_user_clean(user: object) -> str:
    """Validate a user record using guard clauses.

    Args:
        user: The value expected to contain a user dictionary.

    Returns:
        A status message describing the first validation result.
    """
    if user is None:
        return "no user"
    if not isinstance(user, dict):
        return "not a dict"
    if "email" not in user or "@" not in user.get("email", ""):
        return "invalid email"
    if user.get("age", 0) < 18:
        return "underage"
    return "valid"


# Stretch task: add a name validation without increasing nesting depth.
def validate_user_with_name(user: object) -> str:
    """Validate a user record, including a non-empty name.

    Args:
        user: The value expected to contain a user dictionary.

    Returns:
        A status message describing the first validation result.
    """
    if user is None:
        return "no user"
    if not isinstance(user, dict):
        return "not a dict"
    if "email" not in user or "@" not in user.get("email", ""):
        return "invalid email"
    if user.get("age", 0) < 18:
        return "underage"
    if not str(user.get("name", "")).strip():
        return "invalid name"
    return "valid"


def main() -> None:
    """Run sample checks for all Assignment 1 tasks."""
    print("Shipping:", shipping_fee(3.0, "local"))
    print("Shipping:", shipping_fee(7.5, "national"))
    print("Shipping:", shipping_fee(2.0, "international"))
    print("Traffic:", signal_action("GREEN"))
    print("Emergency:", signal_action("red", is_emergency=True))
    print("User:", validate_user_clean({"email": "sid@example.com", "age": 25}))
    print(
        "User with name:",
        validate_user_with_name(
            {"name": "Sid", "email": "sid@example.com", "age": 25}
        ),
    )


if __name__ == "__main__":
    main()


# Reflection:
# Guard clauses check invalid or exceptional cases first and return immediately.
# This keeps the normal path flat, reduces indentation, and makes each condition
# easier to test independently than deeply nested if statements.
