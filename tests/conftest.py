import pytest
from fastapi.testclient import TestClient
from main import app
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete

from db import sessionlocal
from main import app
from models import Link


@pytest.fixture
def clean_links():
    db = sessionlocal()
    try:
        db.execute(delete(Link))
        db.commit()
    finally:
        db.close()


@pytest.fixture
def client(clean_links):
    yield TestClient(app)



