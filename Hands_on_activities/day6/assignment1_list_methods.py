"""Day 6 Assignment 1: List methods and the mutation return-value trap."""

from collections import deque
from timeit import timeit


def demonstrate_methods() -> None:
    """Demonstrate common list methods and their effects.

    Shows append, insert, extend, remove, pop, index, count, and clear.
    The original list is kept unchanged when demonstrating clear().
    """
    scores = [85, 42, 91, 67, 78, 55, 96]
    print("Starting scores:", scores)

    scores.append(88)
    print("After append(88):", scores)

    scores.insert(0, 100)
    print("After insert(0, 100):", scores)

    scores.extend([72, 65])
    print("After extend([72, 65]):", scores)

    scores.remove(42)
    print("After remove(42):", scores)

    removed_last = scores.pop()
    print(f"After pop() removed {removed_last}:", scores)

    removed_first = scores.pop(0)
    print(f"After pop(0) removed {removed_first}:", scores)

    print("index(91):", scores.index(91))
    print("count(92):", scores.count(92))

    original = scores.copy()
    cleared_copy = scores.copy()
    cleared_copy.clear()
    print("After clear() on copy:", cleared_copy)
    print("Original list remains:", original)


def demonstrate_mutation_fixes() -> None:
    """Show the incorrect and corrected ways to use mutating methods.

    Mutating list methods change the existing list and return None.
    """
    names = ["Charlie", "Alice", "Bob"]

    # Bug A: sort() changes names and returns None.
    names.sort()
    sorted_names = names
    print("Bug A fixed with sort():", sorted_names)

    # Alternative approach: sorted() returns a new sorted list.
    original_names = ["Charlie", "Alice", "Bob"]
    sorted_names_copy = sorted(original_names)
    print("Bug A fixed with sorted():", sorted_names_copy)
    print("Original names remain:", original_names)

    # Bug B: append() changes data and returns None.
    data = [1, 2, 3]
    data.append(4)
    new_data = data
    print("Bug B fixed:", new_data)

    # Bug C: reverse() changes items and returns None.
    items = [5, 3, 1, 4, 2]
    items.reverse()
    result = items
    print("Bug C fixed:", result)


def benchmark_front_insertion(size: int = 100_000) -> None:
    """Compare front insertion in a list and appendleft in a deque.

    Args:
        size: Number of existing items in each collection.
    """
    list_setup = f"items = list(range({size}))"
    deque_setup = f"items = deque(range({size}))"

    list_time = timeit("items.insert(0, -1)", setup=list_setup, number=100)
    deque_time = timeit(
        "items.appendleft(-1)",
        setup="from collections import deque\n" + deque_setup,
        number=100,
    )
    print(f"List insert(0): {list_time:.6f} seconds")
    print(f"Deque appendleft: {deque_time:.6f} seconds")
    print(f"List/deque time ratio: {list_time / deque_time:.2f}x")


def main() -> None:
    """Run Assignment 1 demonstrations."""
    demonstrate_methods()
    print()
    demonstrate_mutation_fixes()
    print()
    # Stretch task: uncomment to run the timing benchmark.
    # benchmark_front_insertion()


if __name__ == "__main__":
    main()


# Reflection:
# Mutating methods return None to make it clear that they change an existing
# object rather than create a new one. This avoids confusing mutation with
# transformation and helps prevent chained operations that hide side effects.
# If append() returned the list, code could encourage long mutation chains,
# making it harder to see which statement changes the original list.
