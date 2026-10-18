from fastapi import FastAPI, Depends, HTTPException
from typing import Annotated
from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from config import settings
from db import get_db
import logging
import sys

from models import Link
from schemas import LinkCreate, LinkResponse
from utils import generate_code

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


max_code_attempts = 5

@app.post("/links", response_model=LinkResponse, status_code=201)
def create_link(data: LinkCreate, db: Annotated[Session, Depends(get_db)]):
    for _ in range(max_code_attempts):
        link = Link(code=generate_code(), original_url=str(data.url))
        db.add(link)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            continue

        db.refresh(link)
        logger.info("created new link with code %s", link.code)
        return link

    logger.error("could not generate a unique code after %d attempts", max_code_attempts)
    raise HTTPException(status_code=500, detail="Could not generate a unique code")

    

