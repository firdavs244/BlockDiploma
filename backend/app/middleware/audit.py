"""Audit logging middleware — logs all API requests."""

import logging
import time

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("blockdiploma.audit")


class AuditMiddleware(BaseHTTPMiddleware):
    """Log all API requests with method, path, status code, and duration.

    This is request-level logging. Business-level audit logging is done
    in the service layer via AuditLogRepository.
    """

    async def dispatch(self, request: Request, call_next):
        """Process request and log API call details."""
        start = time.perf_counter()

        response = await call_next(request)

        duration_ms = (time.perf_counter() - start) * 1000

        if request.url.path.startswith("/api/"):
            client_ip = request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
            if not client_ip and request.client:
                client_ip = request.client.host

            logger.info(
                "API request",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "status": response.status_code,
                    "duration_ms": round(duration_ms, 2),
                    "client_ip": client_ip,
                    "user_agent": request.headers.get("User-Agent", ""),
                },
            )

        return response
