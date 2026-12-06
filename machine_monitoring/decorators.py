from functools import wraps
from time import perf_counter
from typing import Callable


def log_execution_time(label: str):
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = perf_counter()
            result = func(*args, **kwargs)
            execution_time = perf_counter() - start_time

            print(f"{label} completed in {execution_time:.4f} seconds")

            return result

        return wrapper

    return decorator
