"""
Assignment 4 — Sets and Set Operations
UST ELEVATE · Pre-Onboarding Python Full-Stack Program
Day 7 · Sprint 1, Week 2
"""
from collections.abc import Callable

PERMISSIONS: dict[str, set[str]] = {
    "alice":   {"read", "write", "delete", "admin"},
    "bob":     {"read", "write"},
    "charlie": {"read"},
    "diana":   {"read", "write", "delete"},
    "eve":     {"read", "admin"},
}


# ── Task 1: Set fundamentals and membership ──────────────────────────────────

def unique_cities(trainees: list[dict]) -> list[str]:
    """Return a sorted list of unique city values from a list of trainee dicts.

    Args:
        trainees: List of dicts, each expected to contain a 'city' key.

    Returns:
        Alphabetically sorted list of unique city names.
    """
    return sorted({t.get("city") for t in trainees if t.get("city")})


def fast_lookup(items: list[str]) -> Callable[[str], bool]:
    """Build a set once and return a closure that performs O(1) membership checks.

    The set is constructed only when fast_lookup() is called, not on each check.

    Args:
        items: List of strings to include in the lookup set.

    Returns:
        A callable that takes one string and returns True if it is in the set.
    """
    item_set: set[str] = set(items)

    def checker(value: str) -> bool:
        """Check membership in the pre-built set.

        Args:
            value: String to look up.

        Returns:
            True if value is in the set, False otherwise.
        """
        return value in item_set

    return checker


def safe_discard_all(s: set, to_remove: list) -> set:
    """Remove each element in to_remove from s using discard() (never raises).

    Args:
        s: The set to modify in place.
        to_remove: Items to remove; silently skipped if already absent.

    Returns:
        The modified set.
    """
    for item in to_remove:
        s.discard(item)
    return s


# ── Task 2: Permission analysis ──────────────────────────────────────────────

def users_with_permission(perm: str, permissions: dict) -> set[str]:
    """Return the set of usernames that hold the given permission.

    Args:
        perm: Permission string to check for (e.g. 'admin').
        permissions: Dict mapping usernames to their permission sets.

    Returns:
        Set of usernames that include perm in their permissions.
    """
    return {user for user, perms in permissions.items() if perm in perms}


def users_with_all(perms: set[str], permissions: dict) -> set[str]:
    """Return users who have ALL of the specified permissions.

    Args:
        perms: Set of permissions that must all be present.
        permissions: Dict mapping usernames to their permission sets.

    Returns:
        Set of usernames whose permission set is a superset of perms.
    """
    return {user for user, up in permissions.items() if perms.issubset(up)}


def users_with_any(perms: set[str], permissions: dict) -> set[str]:
    """Return users who have AT LEAST ONE of the specified permissions.

    Args:
        perms: Set of permissions; at least one must be present.
        permissions: Dict mapping usernames to their permission sets.

    Returns:
        Set of usernames with a non-empty intersection with perms.
    """
    return {user for user, up in permissions.items() if perms & up}


def missing_permissions(
    username: str, required: set[str], permissions: dict
) -> set[str]:
    """Return which required permissions the user does not currently hold.

    Args:
        username: The user to inspect.
        required: Set of permissions that should be present.
        permissions: Dict mapping usernames to their permission sets.

    Returns:
        Set of permissions in required that are absent from the user's set.

    Raises:
        KeyError: If username is not found in permissions.
    """
    if username not in permissions:
        raise KeyError(f"User '{username}' not found in permissions.")
    return required - permissions[username]


def can_elevate(username: str, permissions: dict) -> bool:
    """Return True if user has 'read' and 'write' but NOT 'admin'.

    Single boolean expression — no if/else.

    Args:
        username: The user to check.
        permissions: Dict mapping usernames to their permission sets.

    Returns:
        True if the user qualifies for elevation, False otherwise.
    """
    up = permissions.get(username, set())
    return {"read", "write"}.issubset(up) and "admin" not in up


# ★ Stretch: Permission inheritance
def effective_permissions(
    role_permissions: dict[str, set[str]],
    user_roles: dict[str, list[str]],
) -> dict[str, set[str]]:
    """Build the effective permission set for each user from their role memberships.

    Each user's effective permissions are the union of all their roles' permissions.

    Args:
        role_permissions: Dict mapping role names to permission sets.
        user_roles: Dict mapping usernames to their list of roles.

    Returns:
        Dict mapping each username to their effective (unioned) permission set.
    """
    return {
        user: set().union(*(role_permissions.get(role, set()) for role in roles))
        for user, roles in user_roles.items()
    }


def main() -> None:
    """Run all Assignment 4 demonstrations."""
    print("=== unique_cities ===")
    trainees = [
        {"city": "Chennai"},
        {"city": "Mumbai"},
        {"city": "Chennai"},
        {"city": "Bangalore"},
    ]
    print(unique_cities(trainees))  # ['Bangalore', 'Chennai', 'Mumbai']

    print("\n=== fast_lookup ===")
    checker = fast_lookup(["Alice", "Bob", "Charlie"])
    print(checker("Alice"))   # True
    print(checker("Diana"))   # False

    print("\n=== safe_discard_all ===")
    s = {1, 2, 3, 4, 5}
    print(safe_discard_all(s, [2, 4, 9]))  # {1, 3, 5}

    print("\n=== users_with_permission ===")
    print(users_with_permission("admin", PERMISSIONS))   # {'alice', 'eve'}

    print("\n=== users_with_all ===")
    print(users_with_all({"read", "write", "delete"}, PERMISSIONS))  # {'alice', 'diana'}

    print("\n=== users_with_any ===")
    print(users_with_any({"admin", "delete"}, PERMISSIONS))  # {'alice', 'diana', 'eve'}

    print("\n=== missing_permissions ===")
    print(missing_permissions("bob", {"read", "write", "delete", "admin"}, PERMISSIONS))
    # {'delete', 'admin'}

    print("\n=== can_elevate ===")
    print(can_elevate("bob", PERMISSIONS))      # True  — has read+write, no admin
    print(can_elevate("alice", PERMISSIONS))    # False — has admin
    print(can_elevate("charlie", PERMISSIONS))  # False — no write

    print("\n=== effective_permissions (stretch) ===")
    role_perms: dict[str, set[str]] = {
        "admin":  {"read", "write", "delete", "admin"},
        "editor": {"read", "write"},
        "viewer": {"read"},
    }
    user_roles: dict[str, list[str]] = {
        "alice": ["admin"],
        "bob":   ["editor", "viewer"],
    }
    for user, perms in effective_permissions(role_perms, user_roles).items():
        print(f"  {user}: {sorted(perms)}")
    # alice: ['admin', 'delete', 'read', 'write']
    # bob:   ['read', 'write']


if __name__ == "__main__":
    main()
