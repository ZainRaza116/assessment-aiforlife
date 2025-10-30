import time
from functools import wraps
from typing import Callable, Type, Tuple


def retry(
    exceptions: Tuple[Type[BaseException], ...] = (Exception,),
    max_attempts: int = 3,
    initial_backoff: float = 0.5,
    backoff_factor: float = 2.0,
):
    """Simple retry decorator with exponential backoff.

    Usage:
        @retry(max_attempts=4)
        def call_external():
            ...
    """

    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            attempt = 0
            backoff = initial_backoff
            while True:
                try:
                    return func(*args, **kwargs)
                except exceptions as exc:
                    attempt += 1
                    if attempt >= max_attempts:
                        raise
                    time.sleep(backoff)
                    backoff *= backoff_factor

        return wrapper

    return decorator
