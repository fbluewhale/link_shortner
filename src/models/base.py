from datetime import datetime
from sqlalchemy import Column, DateTime, Boolean, Integer
from sqlalchemy.orm import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()


class BaseMixin:
    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    modified_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    soft_delete = Column(Boolean, default=False, nullable=False)

    def as_dict(self):
        """Return a simple dict representation (non-recursive)."""
        d = {}
        for col in self.__table__.columns:
            val = getattr(self, col.name)
            # convert datetimes to ISO if present
            if isinstance(val, datetime):
                try:
                    d[col.name] = val.isoformat()
                except Exception:
                    d[col.name] = val
            else:
                d[col.name] = val
        return d
