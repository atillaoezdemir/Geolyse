from __future__ import annotations

from dataclasses import dataclass
from threading import Lock
from time import monotonic


@dataclass
class AttemptWindow:
    failures: int
    started_at: float


class LoginRateLimiter:
    def __init__(self, max_attempts: int = 5, window_seconds: int = 300) -> None:
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self._attempts: dict[str, AttemptWindow] = {}
        self._lock = Lock()

    def retry_after(self, client_key: str) -> int | None:
        now = monotonic()
        with self._lock:
            attempt = self._attempts.get(client_key)
            if attempt is None:
                return None
            elapsed = now - attempt.started_at
            if elapsed >= self.window_seconds:
                self._attempts.pop(client_key, None)
                return None
            if attempt.failures < self.max_attempts:
                return None
            return max(1, int(self.window_seconds - elapsed))

    def record_failure(self, client_key: str) -> None:
        now = monotonic()
        with self._lock:
            attempt = self._attempts.get(client_key)
            if attempt is None or now - attempt.started_at >= self.window_seconds:
                self._attempts[client_key] = AttemptWindow(failures=1, started_at=now)
            else:
                attempt.failures += 1

            if len(self._attempts) > 10_000:
                self._remove_expired(now)
            if len(self._attempts) > 10_000:
                oldest_key = min(
                    self._attempts,
                    key=lambda key: self._attempts[key].started_at,
                )
                self._attempts.pop(oldest_key, None)

    def reset(self, client_key: str) -> None:
        with self._lock:
            self._attempts.pop(client_key, None)

    def _remove_expired(self, now: float) -> None:
        expired_keys = [
            key
            for key, attempt in self._attempts.items()
            if now - attempt.started_at >= self.window_seconds
        ]
        for key in expired_keys:
            self._attempts.pop(key, None)


login_rate_limiter = LoginRateLimiter()
