import os

os.environ.setdefault("DATABASE_TYPE", "mysql")
os.environ.setdefault("DATABASE_HOST", "localhost")
os.environ.setdefault("DATABASE_PORT", "3306")
os.environ.setdefault("DATABASE_PASSWORD", "secret")

from contextlib import asynccontextmanager

import pytest
import sqlalchemy
from databases import Database
from fastapi import FastAPI
from fastapi.testclient import TestClient

from wishlist_backend.routes.wish import WishRoutes
from wishlist_backend.tags.metadata import tags_metadata


@pytest.fixture
def client(tmp_path):
    db_file = tmp_path / "wishlist.db"
    metadata = sqlalchemy.MetaData()
    database = Database(f"sqlite+aiosqlite:///{db_file}")
    routes = WishRoutes(database=database, metadata=metadata)

    engine = sqlalchemy.create_engine(f"sqlite:///{db_file}")
    metadata.create_all(engine)
    engine.dispose()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        await database.connect()
        yield
        await database.disconnect()

    app = FastAPI(lifespan=lifespan, openapi_tags=tags_metadata)
    app.include_router(routes.router)

    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


@pytest.fixture
def wish_payload():
    return {
        "product": "Kaffeemaschine",
        "price": 129.99,
        "url": "https://example.com/kaffeemaschine",
        "priority": "Hoch",
    }
