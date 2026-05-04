import logging
import sys

from .enums import LogLevel
from .formatter import JsonFormatter

def setup_logging(level: LogLevel = LogLevel.INFO) -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())

    root_logger = logging.getLogger()
    root_logger.setLevel(level.value)

    if root_logger.hasHandlers():
        root_logger.handlers.clear()

    root_logger.addHandler(handler)