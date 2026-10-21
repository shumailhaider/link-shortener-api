from fastapi import FastAPI, Depends, HTTPException
from typing import Annotated
from sqlalchemy.orm import Session
from sqlalchemy import text, select, update
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from config import settings
from db import get_db
import logging
import sys
from fastapi.responses import RedirectResponse

from models import Link
from schemas import LinkCreate, LinkResponse, LinkStats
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


@app.get("/links/{code}/stats", response_model=LinkStats)
def get_link_stats(code: str, db: Annotated[Session, Depends(get_db)]):
    stmt = select(Link).where(Link.code == code)
    link = db.scalars(stmt).one_or_none()

    if link is None:
        raise HTTPException(status_code=404, detail="Link not found")

    return link


@app.get("/{code}")
def redirect_to_url(code: str, db: Annotated[Session, Depends(get_db)]):
    stmt = select(Link).where(Link.code == code)
    link = db.scalars(stmt).one_or_none()

    if link is None:
        raise HTTPException(status_code=404, detail= "Link not found")

    db.execute(
        update(Link)
        .where(Link.code == code)
        .values(clicks=Link.clicks + 1)
    )
    db.commit()
    logger.info("redirecting code %s", code)
    return RedirectResponse(url= link.original_url, status_code=302)




    

