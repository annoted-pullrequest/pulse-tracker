"""
Shared pytest fixtures.

Each test gets a fresh in-memory SQLite database and a fully wired
AsyncClient against the FastAPI app, with the DB dependency overridden.
"""
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app


@pytest_asyncio.fixture
async def db_session():
    # StaticPool + check_same_thread=False lets a single in-memory SQLite
    # connection be shared safely across the async test session.
    engine = create_async_engine(
        "sqlite+aiosqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        yield session

    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session):
    async def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def auth_headers_factory(client):
    """Returns an async helper: register + login a user, return their auth headers."""

    async def _make(email: str, password: str = "supersecret123", full_name: str = "Test User"):
        await client.post(
            "/api/v1/auth/register",
            json={"email": email, "full_name": full_name, "password": password},
        )
        login_resp = await client.post(
            "/api/v1/auth/login",
            data={"username": email, "password": password},
        )
        token = login_resp.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return _make
