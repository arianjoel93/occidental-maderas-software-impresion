"""Structured, local-only logging for the desktop application."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


class JsonFormatter(logging.Formatter):
    """Write one JSON object per log line without including sensitive payloads."""

    def format(self, record: logging.LogRecord) -> str:
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            event["exception"] = self.formatException(record.exc_info)
        return json.dumps(event, ensure_ascii=False)


def configure_logging(log_dir: Path) -> None:
    """Configure bounded JSON logs under the user's application data directory."""

    log_dir.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("occidental")
    logger.setLevel(logging.INFO)
    logger.propagate = False
    if any(isinstance(handler, RotatingFileHandler) for handler in logger.handlers):
        return

    handler = RotatingFileHandler(
        log_dir / "application.log",
        maxBytes=2 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)

