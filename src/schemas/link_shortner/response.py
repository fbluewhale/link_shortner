from datetime import datetime
from typing import Optional

from pydantic import BaseModel, HttpUrl


class CreateLinkRequest(BaseModel):
    url: HttpUrl
    expire_time: Optional[datetime] = None


class CreateLinkResponse(BaseModel):
    id: int
    url: str
    shorten_link: str
    expire_time: Optional[datetime]
    count: int


class StatsResponse(BaseModel):
    shorten_link: str
    url: str
    count: int
    views: int