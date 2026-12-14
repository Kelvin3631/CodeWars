"""Small in-memory sliding-window rate limiter for sensitive endpoints.

Single-process only. For multi-worker production deployments put a shared limiter
(e.g. Redis-backed slowapi, or the reverse proxy) in front of the API.
"""
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request


class RateLimiter:
    def __init__(self, max_calls: int, per_seconds: int):
        self.max_calls = max_calls
        self.per_seconds = per_seconds
        self._hits: dict[str, deque] = defaultdict(deque)

    def __call__(self, request: Request):
        key = f"{request.url.path}:{request.client.host if request.client else 'unknown'}"
        now = time.monotonic()
        q = self._hits[key]
        while q and now - q[0] > self.per_seconds:
            q.popleft()
        if len(q) >= self.max_calls:
            raise HTTPException(status_code=429, detail="Too many requests. Please slow down.")
        q.append(now)

    def reset(self):
        self._hits.clear()


auth_limiter = RateLimiter(max_calls=10, per_seconds=60)
run_limiter = RateLimiter(max_calls=30, per_seconds=60)
