import formatter
import logger
import enums

formatter.JsonFormatter(enums.LogLevel.INFO)

logger = logger.get_logger(__name__)

logger.info(
    "application_start",
    extra={"service": "backend"}
)