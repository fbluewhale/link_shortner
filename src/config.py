import os
import pytz
class Config:
    LOCAL_TIMEZONE = pytz.timezone( os.getenv('LOCAL_TIMEZONE','Asia/Tehran'))
    # Database connection URL for SQLAlchemy. Default to a local SQLite file for
    # development/testing. Override via the DATABASE_URL env var, e.g.
    # postgresql://user:pass@host:5432/dbname
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./link_shortner.db")
