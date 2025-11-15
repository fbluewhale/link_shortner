from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func

from src.models.base import Base, BaseMixin


class LinkView(Base, BaseMixin):
    __tablename__ = "link_views"

    link_id = Column(Integer, ForeignKey("links.id"), nullable=False, index=True)
    user_ip = Column(String(45), nullable=False)
    viewed_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
