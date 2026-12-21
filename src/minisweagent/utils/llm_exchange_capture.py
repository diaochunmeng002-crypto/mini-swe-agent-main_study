from __future__ import annotations

import os
from collections.abc import Callable, Mapping
from datetime import datetime
from pathlib import Path
from typing import Any

from minisweagent.utils.llm_exchange_logger import LLMExchangeLogger

REDACTED = "[REDACTED]"

_SECRET_KEYS = {
    "api_key",
    "apikey",
    "authorization",
    "proxy_authorization",
    "access_token",
    "refresh_token",
    "id_token",
    "auth_token",
    "password",
    "passwd",
    "secret",
    "client_secret",
    "aws_access_key_id",
    "aws_secret_access_key",
    "x_api_key",
}
_HEADER_CONTAINERS = {"headers", "extra_headers", "http_headers", "default_headers"}


def _normalize_key(key: Any) -> str:
    return str(key).strip().lower().replace("-", "_")


def _is_secret_key(key: Any) -> bool:
    normalized = _normalize_key(key)
    return (
        normalized in _SECRET_KEYS
        or normalized.endswith("_api_key")
        or normalized.endswith(("_secret", "_secret_key", "_password", "_passwd", "_authorization", "_auth_token"))
    )


def redact_sensitive(value: Any, *, key: Any = None) -> Any:
    """Return a JSON-compatible copy with credentials removed."""
    if key is not None and _is_secret_key(key):
        return None if value is None else REDACTED
    if isinstance(value, Mapping):
        if key is not None and _normalize_key(key) in _HEADER_CONTAINERS:
            return {str(header): REDACTED for header in value}
        return {str(item_key): redact_sensitive(item, key=item_key) for item_key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [redact_sensitive(item) for item in value]
    return value


def _enabled(value: str | None) -> bool:
    return (value or "").strip().lower() in {"1", "true", "yes", "on"}


def _default_log_root() -> Path:
    package_parent = Path(__file__).resolve().parents[2]
    project_root = package_parent.parent if package_parent.name == "src" else Path.cwd()
    return project_root / "llm_exchanges"


class LLMExchangeCapture:
    """Opt-in, fail-open capture for non-streaming LLM adapter calls."""

    def __init__(self, *, root: Path | None, session: str | None, model: str, enabled: bool) -> None:
        self.root = root
        self.session = session
        self.model = model
        self.enabled = enabled

    @classmethod
    def from_env(cls, model: str) -> LLMExchangeCapture:
        try:
            configured_dir = os.getenv("MSWEA_LLM_LOG_DIR", "").strip()
            enabled = _enabled(os.getenv("MSWEA_LLM_LOG_ENABLED")) or bool(configured_dir)
            if not enabled:
                return cls(root=None, session=None, model=model, enabled=False)
            root = Path(configured_dir).expanduser() if configured_dir else _default_log_root()
            session = os.getenv("MSWEA_LLM_LOG_SESSION", "").strip() or datetime.now().astimezone().strftime(
                "%Y%m%d_%H%M%S_%f"
            )
            return cls(root=root, session=session, model=model, enabled=True)
        except Exception:
            return cls(root=None, session=None, model=model, enabled=False)

    def capture_call(self, invoke: Callable[[], Any], payload: dict[str, Any]) -> Any:
        if not self.enabled or self.root is None or self.session is None:
            return invoke()
        try:
            logger = LLMExchangeLogger(
                self.root,
                session=self.session,
                model=self.model,
                stream=False,
            )
            payload = redact_sensitive(payload)
        except Exception:
            return invoke()
        return logger.capture_call(invoke, payload)
