import os
from dotenv import load_dotenv

load_dotenv()

os.environ.setdefault('SQLALCHEMY_DATABASE_URL_PROD', 'postgresql://fashionogi_test:test_password@localhost:5432/fashionogi_test',)

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base, get_db
from main import app

test_engine = create_engine(os.getenv('DATABASE_URL'))
TestingSessionLocal = sessionmaker(autocommit = False, autoflush = False, bind = test_engine)

@pytest.fixture(scope = 'session', autouse = True)
def setup_test_database():
    Base.metadata.create_all(bind = test_engine)
    yield
    Base.metadata.drop_all(bind = test_engine)

@pytest.fixture()
def db_session():
    connection = test_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind = connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()