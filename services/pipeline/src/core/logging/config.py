import logging
import sys

from core.logging.enums import LogLevel
from core.logging.formatter import JsonFormatter


def setup_logging(level: LogLevel = LogLevel.INFO):
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())

    logging.basicConfig(
        level=level.value,
        handlers=[handler],
    )