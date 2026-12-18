"""Application logging configuration."""

import logging 
import sys

from app.core.config import settings

def setup_logging()->None:
    log_level = logging.DEBUG if settings.DEBUG else logging.INFO

    formatter = logging.Formatter(
        fmt = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt = "%Y-%m-%d %H:%M:%S",
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    app_logger = logging.getLogger("youexpress")
    app_logger.setLevel(log_level)

    #avoid dup logs when uvicorn reloads
    if not app_logger.handlers:
        app_logger.addHandler(handler)
    app_logger.propagate = False

def get_logger(name: str) -> logging.Logger:
    return logging.getLogger('youexpress.{name}')



