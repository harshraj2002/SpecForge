"""
app/database.py
Async SQLAlchemy engine and session factory.
Creates all tables on startup — no migration tool needed for SQLite MVP.
"""
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


# Async engine — aiosqlite driver handles SQLite async I/O
engine = create_async_engine(
    settings.database_url,
    echo=False,           # Set True to log SQL queries during development
    connect_args={"check_same_thread": False},  # Required for SQLite
)

# Session factory used in route dependencies
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Prevent detached instance errors after commit
)


class Base(DeclarativeBase):
    """All ORM models inherit from this base."""
    pass


async def create_tables() -> None:
    """Create all database tables on app startup."""
    async with engine.begin() as conn:
        # Import all models so SQLAlchemy knows about them
        from app.models import project, artifact, chat_message  # noqa: F401
        await conn.run_sync(Base.metadata.create_all)


async def get_db() -> AsyncSession:
    """FastAPI dependency that yields a DB session per request."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
