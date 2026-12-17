"""Short-lived in-memory report store (session cookies cannot hold full reports)."""

from __future__ import annotations

import secrets
import time
from typing import Any

# token -> {markdown, html, client, expires_at}
_STORE: dict[str, dict[str, Any]] = {}
_TTL_SECONDS = 60 * 60  # 1 hour


def _purge() -> None:
    now = time.time()
    expired = [k for k, v in _STORE.items() if float(v.get("expires_at", 0)) < now]
    for k in expired:
        _STORE.pop(k, None)


def save(markdown: str, html: str, client: str) -> str:
    _purge()
    token = secrets.token_urlsafe(16)
    _STORE[token] = {
        "markdown": markdown,
        "html": html,
        "client": client,
        "expires_at": time.time() + _TTL_SECONDS,
    }
    return token


def get(token: str | None) -> dict[str, Any] | None:
    if not token:
        return None
    _purge()
    return _STORE.get(token)
