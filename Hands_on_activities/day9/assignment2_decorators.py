import time
from functools import wraps
from typing import Callable, TypeVar, ParamSpec

P = ParamSpec('P')
R = TypeVar('R')


# --- Task 1: The announce decorator - both forms ---
def announce(func: Callable[P, R]) -> Callable[P, R]:
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print(f'>>> calling {func.__name__}')
        result = func(*args, **kwargs)
        print(f'<<< {func.__name__} done')
        return result
    return wrapper


def greet() -> None:
    print('Hello!')


# Manual decoration
greet = announce(greet)


@announce
def farewell() -> None:
    print('Goodbye!')


# --- Task 2: A timing decorator ---
def timer(func: Callable[P, R]) -> Callable[P, R]:
    print(f'decorating {func.__name__}')  # Runs at definition time, once

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f'{func.__name__} took {elapsed:.4f}s')
        return result
    return wrapper


@timer
def slow_add(a: int, b: int) -> int:
    time.sleep(0.2)
    return a + b


# --- Stretch: count_calls decorator ---
def count_calls(func: Callable[P, R]) -> Callable[P, R]:
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        wrapper.calls += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)
    wrapper.calls = 0  # type: ignore[attr-defined]
    return wrapper


@count_calls
def my_func() -> str:
    return 'ping'


if __name__ == '__main__':
    print('--- Starting main execution ---')
    greet()
    # Captured output for greet():
    # >>> calling greet
    # Hello!
    # <<< greet done

    farewell()
    # Output pattern for farewell() is identical to the manual greet() form:
    # >>> calling farewell
    # Goodbye!
    # <<< farewell done

    # Note on timer(): 'decorating slow_add' printed BEFORE '--- Starting main execution ---'
    # because decoration executes immediately when the `def slow_add` statement is evaluated.
    print('Result:', slow_add(3, 4))

    # Stretch test
    my_func()
    my_func()
    my_func()
    print('my_func.calls ->', my_func.calls)  # type: ignore[attr-defined]

