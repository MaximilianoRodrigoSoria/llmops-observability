"""Middleware HTTP: asigna un request_id, mide la latencia total y loguea el acceso.

El request_id se vincula al contexto de structlog para que todos los logs del
request (y los de negocio) queden correlacionados.
"""

from __future__ import annotations

import time
import uuid

import structlog
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request


class RequestContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
        structlog.contextvars.bind_contextvars(request_id=request_id)
        start = time.perf_counter()
        try:
            response = await call_next(request)
            response.headers["x-request-id"] = request_id
            return response
        finally:
            latency_ms = round((time.perf_counter() - start) * 1000, 2)
            structlog.get_logger().info(
                "http_request",
                path=request.url.path,
                method=request.method,
                latency_ms=latency_ms,
            )
            structlog.contextvars.clear_contextvars()
