from packages.core.logging import get_logger

logger = get_logger(__name__)
logger.info(
    "application_start",
    extra={"service": "backend"}
)