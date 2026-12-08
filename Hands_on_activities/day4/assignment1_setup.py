"""Assignment 1 - Environment Setup and Object Model.

Demonstrates environment verification, object identity, and mutable defaults.
"""

import platform
import pip
import sys


def print_environment_info() -> None:
    """Print the current Python, pip, and virtual environment information.

    Returns:
        None.
    """
    print("Python:", platform.python_version())
    print("pip:", pip.__version__)

    if sys.prefix != sys.base_prefix:
        print("Environment: virtual environment active")
    else:
        print("Environment: virtual environment NOT active")


def demonstrate_labels() -> None:
    """Show that two variable names can refer to the same list.

    Returns:
        None.
    """
    a = [1, 2, 3]
    b = a

    print("id(a):", id(a))
    print("id(b):", id(b))
    print("id(a) == id(b):", id(a) == id(b))

    # Both names point to the same list object, so this mutation is visible
    # through both names.
    a[0] = 99

    print("After modifying through 'a':")
    print("a =", a)
    print("b =", b)


def append_to_batch(name: str, batch: list[str] = []) -> list[str]:
    """Demonstrate the mutable default argument bug.

    Args:
        name: Trainee name to append.
        batch: Shared default list (intentionally buggy).

    Returns:
        The updated batch.
    """
    batch.append(name)
    return batch


def append_to_batch_fixed(
    name: str, batch: list[str] | None = None
) -> list[str]:
    """Append a trainee using a fresh list when no batch is supplied.

    Args:
        name: Trainee name to append.
        batch: Optional batch list.

    Returns:
        The updated batch.
    """
    if batch is None:
        batch = []

    batch.append(name)
    return batch


def demonstrate_reference_count() -> None:
    """Show how the reference count changes when an alias is deleted.

    Returns:
        None.
    """
    a = [10, 20]
    b = a

    print("Reference count with two names:", sys.getrefcount(a))
    del b
    print("Reference count after deleting b:", sys.getrefcount(a))


def main() -> None:
    """Run all Assignment 1 demonstrations.

    Returns:
        None.
    """
    print("=== Environment Information ===")
    print_environment_info()

    print("\n=== Labels and Object Identity ===")
    demonstrate_labels()

    print("\n=== Mutable Default Argument Bug ===")
    print("Call 1:", append_to_batch("Alice"))
    print("Call 2:", append_to_batch("Bob"))

    print("\n=== Fixed Mutable Default ===")
    print("Call 1:", append_to_batch_fixed("Alice"))
    print("Call 2:", append_to_batch_fixed("Bob"))

    print("\n=== Optional Stretch: Reference Count ===")
    demonstrate_reference_count()


if __name__ == "__main__":
    main()
