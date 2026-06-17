"""Shared test fixtures — SQLite :memory: database and FastAPI TestClient."""

import pytest
from sqlalchemy import create_engine, event, inspect
from sqlalchemy.orm import sessionmaker, Session

from inventory.infrastructure.persistence.database import Base

# Force model imports so Base.metadata is populated BEFORE any engine is created
from inventory.infrastructure.persistence.models import (  # noqa: F401, E402
    product_model,
    category_model,
    stock_item_model,
    stock_movement_model,
    supplier_model,
    user_model,
)


@pytest.fixture(scope="function")
def db_engine():
    """Create a fresh SQLite :memory: engine with tables for each test."""
    engine = create_engine(
        "sqlite:///file:testdb?mode=memory&cache=shared",
        echo=False,
        connect_args={"check_same_thread": False},
    )

    @event.listens_for(engine, "connect")
    def _set_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.close()

    # Create all tables via a connection (triggers the connect event)
    with engine.connect() as conn:
        Base.metadata.create_all(bind=conn)
        conn.commit()

    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture(scope="function")
def db_session(db_engine):
    """Create a session bound to the isolated test engine."""
    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    session = TestSession()
    yield session
    session.rollback()
    session.close()


@pytest.fixture(scope="function")
def test_client(db_session: Session, db_engine):
    """Create a FastAPI TestClient that uses the isolated test database."""
    from fastapi.testclient import TestClient
    from inventory.infrastructure.web.app import create_app
    from inventory.infrastructure.web.dependencies import get_db

    app = create_app()

    # Override get_db to use test session (bound to test engine)
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        yield client
