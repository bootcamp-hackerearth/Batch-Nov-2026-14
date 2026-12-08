"""
Assignment 1 — Dict Fundamentals and Methods
UST ELEVATE · Pre-Onboarding Python Full-Stack Program
Day 7 · Sprint 1, Week 2
"""

CONFIG: dict[str, object] = {
    "host": "localhost",
    "port": 5000,
    "debug": False,
    "max_connections": 100,
    "db_name": "trainee_db",
}


def get_config(key: str, default: object = None) -> object:
    """Return the value for key from CONFIG, or default if the key is missing.

    Args:
        key: The configuration key to look up.
        default: Value to return when key is absent. Defaults to None.

    Returns:
        The stored value for key, or default.
    """
    return CONFIG.get(key, default)


def update_config(updates: dict[str, object]) -> None:
    """Merge updates into CONFIG, printing each changed key's old and new value.

    Args:
        updates: Dict of keys and new values to apply to CONFIG.
    """
    for k, new_val in updates.items():
        old_val = CONFIG.get(k, "<not set>")
        CONFIG[k] = new_val
        print(f"{k}: {old_val} --> {new_val}")


def reset_config(key: str) -> bool:
    """Remove a key from CONFIG using .pop().

    Args:
        key: The configuration key to remove.

    Returns:
        True if the key existed and was removed, False if it was absent.
    """
    _sentinel = object()
    removed = CONFIG.pop(key, _sentinel)
    return removed is not _sentinel


def describe_config() -> list[str]:
    """Return formatted summary lines for every CONFIG entry.

    Returns:
        List of strings in the form 'key = value (type)'.
    """
    return [f"{k} = {v} ({type(v).__name__})" for k, v in CONFIG.items()]


# ★ Stretch
def register_service(name: str, services: dict) -> str:
    """Add a service to services with an empty endpoints list if not already present.

    Uses .setdefault() so an existing service is never overwritten.

    Args:
        name: Service name to register.
        services: The services registry dict (modified in place).

    Returns:
        'new' if the service was freshly created, 'exists' if already present.
    """
    already_exists = name in services
    services.setdefault(name, {"endpoints": []})
    return "exists" if already_exists else "new"


def main() -> None:
    """Run all Assignment 1 demonstrations."""
    print("=== get_config ===")
    print(get_config("host"))                   # 'localhost'
    print(get_config("missing"))                # None
    print(get_config("missing", "default"))     # 'default'

    print("\n=== update_config ===")
    update_config({"debug": True, "port": 8080})
    # debug: False --> True
    # port: 5000 --> 8080

    print("\n=== reset_config ===")
    print(reset_config("debug"))        # True
    print(reset_config("missing_key"))  # False

    print("\n=== describe_config ===")
    for line in describe_config():
        print(line)

    print("\n=== register_service (stretch) ===")
    services: dict = {}
    print(register_service("auth", services))   # 'new'
    print(register_service("auth", services))   # 'exists'
    print(services)


if __name__ == "__main__":
    main()
