"""Rate limiting for API calls."""

import time
from collections import deque


class RateLimiter:
    """Rate limiter to ensure max 10 API calls per minute."""

    def __init__(self, max_calls: int = 10, time_window: int = 60):
        """Initialize rate limiter.

        Args:
            max_calls: Maximum number of calls allowed.
            time_window: Time window in seconds.
        """
        self.max_calls = max_calls
        self.time_window = time_window
        self.calls = deque()

    def is_rate_limited(self) -> bool:
        """Check if rate limited.

        Returns:
            True if rate limited, False otherwise.
        """
        now = time.time()

        # Remove calls outside the time window
        while self.calls and self.calls[0] < now - self.time_window:
            self.calls.popleft()

        return len(self.calls) >= self.max_calls

    def get_wait_time(self) -> float:
        """Get the wait time before the next call is allowed.

        Returns:
            Wait time in seconds.
        """
        if not self.is_rate_limited():
            return 0

        oldest_call = self.calls[0]
        wait_time = (oldest_call + self.time_window) - time.time()
        return max(0, wait_time)

    def record_call(self) -> None:
        """Record an API call."""
        self.calls.append(time.time())


# Global rate limiter instance
_rate_limiter = RateLimiter()


def is_rate_limited() -> bool:
    """Check if rate limited."""
    return _rate_limiter.is_rate_limited()


def get_wait_time() -> float:
    """Get the wait time before the next call is allowed."""
    return _rate_limiter.get_wait_time()


def record_call() -> None:
    """Record an API call."""
    _rate_limiter.record_call()


def reset() -> None:
    """Reset the rate limiter."""
    _rate_limiter.calls.clear()
