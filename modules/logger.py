"""
Central logging configuration for the Theatre Costume Wardrobe Assistant.

Usage in any module:

    from modules.logger import get_logger

    logger = get_logger(__name__)
    logger.info("Something happened: %s", detail)

Configuration (all optional, via environment variables / .env):

    LOG_LEVEL   DEBUG | INFO | WARNING | ERROR | CRITICAL   (default: INFO)
    LOG_DIR     Directory for log files                       (default: <project>/logs)
    LOG_TO_FILE true | false                                  (default: true)

All loggers live under the "wardrobe" namespace, so handlers are attached
exactly once, no matter how many modules import this helper (important under
Streamlit, which re-executes scripts on every interaction).
"""

import logging
import os
from logging.handlers import RotatingFileHandler

ROOT_LOGGER_NAME = "wardrobe"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

MAX_LOG_BYTES = 1_000_000  # 1 MB per file
BACKUP_COUNT = 3           # keep 3 rotated files

_configured = False


def _resolve_level(value):
    """Convert a level name such as 'debug' into a logging constant."""
    level = logging.getLevelName(str(value).upper())
    return level if isinstance(level, int) else logging.INFO


def setup_logging(force=False):
    """
    Configure the root 'wardrobe' logger (console + rotating file).

    Safe to call repeatedly; it only configures once unless force=True.
    """
    global _configured

    root = logging.getLogger(ROOT_LOGGER_NAME)

    if _configured and not force:
        return root

    # Remove previous handlers when reconfiguring
    for handler in list(root.handlers):
        root.removeHandler(handler)
        handler.close()

    root.setLevel(_resolve_level(os.getenv("LOG_LEVEL", "INFO")))
    root.propagate = False

    formatter = logging.Formatter(LOG_FORMAT, DATE_FORMAT)

    console = logging.StreamHandler()
    console.setFormatter(formatter)
    root.addHandler(console)

    if os.getenv("LOG_TO_FILE", "true").lower() != "false":
        log_dir = os.getenv("LOG_DIR", os.path.join(BASE_DIR, "logs"))
        try:
            os.makedirs(log_dir, exist_ok=True)
            file_handler = RotatingFileHandler(
                os.path.join(log_dir, "wardrobe.log"),
                maxBytes=MAX_LOG_BYTES,
                backupCount=BACKUP_COUNT,
                encoding="utf-8",
            )
            file_handler.setFormatter(formatter)
            root.addHandler(file_handler)
        except OSError as exc:
            # Logging must never crash the app (e.g. read-only filesystem)
            root.warning("File logging disabled (%s)", exc)

    _configured = True
    return root


def get_logger(name=None):
    """
    Return a logger inside the 'wardrobe' namespace.

    get_logger("modules.alteration") -> "wardrobe.modules.alteration"
    """
    setup_logging()

    if not name:
        return logging.getLogger(ROOT_LOGGER_NAME)

    if name.startswith(ROOT_LOGGER_NAME + "."):
        return logging.getLogger(name)

    return logging.getLogger(f"{ROOT_LOGGER_NAME}.{name}")
