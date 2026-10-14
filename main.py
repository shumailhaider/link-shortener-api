from fastapi import FastAPI, Depends, HTTPException
from typing import Annotated
from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from config import settings
from db import get_db
import logging
import sys

logging.basicConfig(level=settings.log_level, 
                    stream=sys.stdout, 
                    format= "%(asctime)s - %(levelname)s - %(name)s %(message)s")

app = FastAPI(title= settings.app_name)

logger = logging.getLogger(__name__)
logger.info("The app is working")

@app.get("/health")
def root(db: Annotated[Session, Depends(get_db)]):
    logger.debug("Checking database")
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError: 
        logger.exception("Database health check failed")
        raise HTTPException(status_code=503, detail= {"status": "error", "database": "unreachable"})
     
    return{"status": "ok"}


    

