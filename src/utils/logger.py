import logging
from src.core.config import settings

def setup_logging():
    log_level = settings.LOG_LEVEL.upper()
    logging.basicConfig(
        level=getattr(logging, log_level),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler()
        ]
    )
