from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer

from src.models.base import Base, BaseMixin


class Link(Base, BaseMixin):
    __tablename__ = "links"

    url = Column(String(2048), nullable=False)
    shorten_link = Column(String(255), nullable=False, unique=True, index=True)
    expire_time = Column(DateTime(timezone=True), nullable=True)
    count = Column(Integer, default=0, nullable=False)
