"""
tests/conftest.py
Shared pytest fixtures for SpecForge backend tests.

Uses an in-memory SQLite database so tests are:
  - Isolated (no shared state between tests)
  - Fast (no disk I/O)
  - Safe (never touch production data)
"""
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.database import Base, get_db
from app.main import app

# ── In-memory test database ───────────────────────────────────────────────────

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestSessionLocal = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    """Create fresh tables before each test, drop after."""
    async with test_engine.begin() as conn:
        from app.models import project, artifact, chat_message  # noqa
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session():
    """Yield a test DB session."""
    async with TestSessionLocal() as session:
        yield session


@pytest_asyncio.fixture
async def client(db_session):
    """
    Async HTTP test client with the test DB injected.
    Overrides the real `get_db` dependency with the test session.
    """
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac

    app.dependency_overrides.clear()


# ── Data factories ────────────────────────────────────────────────────────────

def make_project_data(**kwargs) -> dict:
    """Generate valid project creation payload."""
    defaults = {
        "name": "Test Project",
        "description": "A test project for unit testing",
        "model": "qwen2.5-coder:7b",
    }
    return {**defaults, **kwargs}
