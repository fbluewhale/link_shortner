import os
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session

from src.config import Config


db = None



# ---------------- SQLAlchemy setup ----------------
# Create a SQLAlchemy engine with a connection pool. The DATABASE_URL is read
# from `src.config.Config.DATABASE_URL`. When using SQLite the pool options are
# omitted because the SQLite dialect uses a different pooling strategy.
DATABASE_URL = getattr(Config, "DATABASE_URL", os.getenv("DATABASE_URL", "sqlite:///./link_shortner.db"))

_engine_kwargs = {
    "pool_pre_ping": True,
}

if not DATABASE_URL.startswith("sqlite"):
    # sensible defaults, can be overridden via env
    _engine_kwargs.update({
        "pool_size": int(os.getenv("DB_POOL_SIZE", "5")),
        "max_overflow": int(os.getenv("DB_MAX_OVERFLOW", "10")),
    })

engine = create_engine(DATABASE_URL, **_engine_kwargs)

# Session factory (sync). Use `scoped_session` if your app needs a thread-local session.
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
ScopedSession = scoped_session(SessionLocal)


def get_engine():
    """Return the SQLAlchemy Engine instance."""
    return engine


def get_db_session() -> Generator:
    """Yield a database session for use with FastAPI dependencies.

    Usage in FastAPI:
        def endpoint(db: Session = Depends(get_db_session)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

