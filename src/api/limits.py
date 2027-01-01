"""What one visitor may ask of the public API before any quota applies (ADR-142)."""

from __future__ import annotations

import threading
import time
from collections import Counter
from collections.abc import Callable

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send


class BodyLimit:
    """Refuses a body over ``max_bytes`` while it arrives, also when it declares no length."""

    def __init__(self, app: ASGIApp, max_bytes: int) -> None:
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        body = bytearray()
        more = True
        while more:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            body += message.get("body", b"")
            more = message.get("more_body", False)
            if len(body) > self.max_bytes:
                await JSONResponse({"detail": "The request is too large."}, status_code=413)(scope, receive, send)
                return
        delivered = False

        async def replay() -> Message:
            nonlocal delivered
            if delivered:
                return await receive()
            delivered = True
            return {"type": "http.request", "body": bytes(body), "more_body": False}

        await self.app(scope, replay, send)


class RateLimiter:
    """At most ``limit`` calls per visitor in each ``window`` seconds, counted in this process."""

    def __init__(self, limit: int, window: float = 60.0, clock: Callable[[], float] = time.monotonic) -> None:
        self._limit = limit
        self._window = window
        self._clock = clock
        self._lock = threading.Lock()
        self._started = clock()
        self._calls: Counter[str] = Counter()

    def allow(self, visitor: str) -> bool:
        with self._lock:
            now = self._clock()
            if now - self._started >= self._window:  # one shared window, so the counts never pile up
                self._started = now
                self._calls.clear()
            self._calls[visitor] += 1
            return self._calls[visitor] <= self._limit
