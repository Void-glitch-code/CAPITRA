
import os
from pathlib import Path

import pytest
from dotenv import dotenv_values
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

# Load test configuration before importing the application.
TEST_ENV_PATH = Path(__file__).resolve().parents[1] / ".env.test"
test_config = dotenv_values(TEST_ENV_PATH)

for key, value in test_config.items():
    if value is not None:
        os.environ[key] = value

from app.core.config import settings
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.db import models  # noqa: F401


@pytest.fixture(scope="session")
def test_engine():
    # Safety check: never run tests against the development database.
    database_name = settings.database_url.rsplit("/", 1)[-1].split("?")[0]

    if database_name != "capitra_test":
        pytest.exit(
            "Unsafe test database configuration. Expected capitra_test.",
            returncode=1,
        )

    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,
    )

    Base.metadata.create_all(bind=engine)

    yield engine

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def db_session(test_engine):
    connection = test_engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
        autoflush=False,
        expire_on_commit=False,
    )

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    from fastapi.testclient import TestClient

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
