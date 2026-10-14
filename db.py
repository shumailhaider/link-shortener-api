from sqlalchemy import create_engine
from config import settings
from sqlalchemy.orm import sessionmaker

engine = create_engine(settings.database_url)

sessionlocal = sessionmaker(bind= engine)

def get_db():
    db = sessionlocal()
    try:
        yield db
    finally:
        db.close()