"""Redis-based rate limiting middleware."""

import time

from fastapi import Request
from fastapi.responses import JSONResponse
from redis.asyncio import Redis
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.responses import error_response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting based on client IP address.

    Uses Redis sliding window counter.

    Limits:
    - Auth login endpoint (/api/v1/auth/login): 10 requests per minute
    - Public verification endpoints (/api/v1/verify/*): 30 requests per minute
    - Other API endpoints: 100 requests per minute
    """

    def __init__(self, app, redis_url: str) -> None:
        """Initialize with the ASGI app and Redis connection URL."""
        super().__init__(app)
        self._redis: Redis | None = None
        self._redis_url = redis_url

    async def _get_redis(self) -> Redis:
        """Lazily initialize and return a Redis connection."""
        if self._redis is None:
            self._redis = Redis.from_url(self._redis_url, decode_responses=True)
        return self._redis

    def _get_limit(self, path: str) -> tuple[int, int]:
        """Return (max_requests, window_seconds) for a given path."""
        if "/auth/login" in path:
            return 10, 60
        if "/verify" in path:
            return 30, 60
        return 100, 60

    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP from X-Forwarded-For or connection info."""
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.client.host if request.client else "unknown"

    async def dispatch(self, request: Request, call_next):
        """Check rate limit before processing the request."""
        if not request.url.path.startswith("/api/"):
            return await call_next(request)

        client_ip = self._get_client_ip(request)
        max_requests, window = self._get_limit(request.url.path)
        key = f"rate_limit:{client_ip}:{request.url.path}:{int(time.time()) // window}"

        try:
            redis = await self._get_redis()
            current = await redis.incr(key)
            if current == 1:
                await redis.expire(key, window)

            remaining = max(0, max_requests - current)

            if current > max_requests:
                return JSONResponse(
                    status_code=429,
                    content=error_response(
                        code="RATE_LIMIT_EXCEEDED",
                        message=f"Too many requests. Limit: {max_requests} per {window}s",
                    ),
                    headers={
                        "X-RateLimit-Limit": str(max_requests),
                        "X-RateLimit-Remaining": "0",
                        "Retry-After": str(window),
                    },
                )

            response = await call_next(request)
            response.headers["X-RateLimit-Limit"] = str(max_requests)
            response.headers["X-RateLimit-Remaining"] = str(remaining)
            return response

        except Exception:
            # If Redis is down, allow the request through (fail open)
            return await call_next(request)
