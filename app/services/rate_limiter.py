
from collections import deque
from threading import Lock
from time import monotonic

from app.config import RATE_LIMIT_WINDOW

request_history = {}
lock = Lock()


def is_rate_limited(
    key, max_requests, window_seconds=RATE_LIMIT_WINDOW
):
    with lock:
        current_time = monotonic()

        # Remove expired request histories
        expired_keys = [
            k for k, (_, expires_at) in request_history.items()
            if expires_at <= current_time
        ]

        for expired_key in expired_keys:
            del request_history[expired_key]

        if key not in request_history:
            request_history[key] = (
                deque(),
                current_time + window_seconds
            )

        timestamps, _ = request_history[key]

        # Remove requests outside the time window
        while timestamps and (
            current_time - timestamps[0] >= window_seconds
        ):
            timestamps.popleft()

        # Check whether the limit has been reached
        if len(timestamps) >= max_requests:
            return True

        # Record the new request
        timestamps.append(current_time)

        request_history[key] = (
            timestamps,
            current_time + window_seconds
        )

        return False
