from fastapi import FastAPI
from config import settings
import logging
import sys

logging.basicConfig(level=settings.log_level, 
                    stream=sys.stdout, 
                    format= "%(asctime)s - %(levelname)s - %(name)s %(message)s")

app = FastAPI(title= settings.app_name)

logger = logging.getLogger(__name__)
logger.info("The app is working")

@app.get("/health")
def root():
    logger.debug("Status is returning")
    return{"status": "ok"}


    

