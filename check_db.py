import logging 
import sys
from sqlalchemy import text
from db import engine
from config import settings

logging.basicConfig(level=settings.log_level, 
                    stream=sys.stdout, 
                    format= "%(asctime)s - %(levelname)s - %(name)s %(message)s")

logger = logging.getLogger(__name__)


with engine.connect() as conn:
    result = conn.execute(text("SELECT 1"))
    logger.info("SELCT 1 returned %s", result.scalar())