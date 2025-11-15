from pydantic import BaseModel
from typing import Any, Optional
from datetime import datetime


class RequestLog(BaseModel):
    req_method: str
    req_url: str
    req_data: Any = {}
    client_ip: Optional[str] = None
    user_id: Optional[str] = None
    username: Optional[str] = None
    req_time: datetime = datetime.utcnow()


class ResponseLog(BaseModel):
    res_status_code: int
    duration: float
    res_data: Any = {}
    res_time: datetime = datetime.utcnow()


class LogBase(BaseModel):
    application_ip: Optional[str] = None
    browser: Optional[str] = None
    client_ip: Optional[str] = None
    tracking_number: Optional[str] = None
    req_data: Any = {}
    req_method: Optional[str] = None
    req_time: Optional[datetime] = None
    req_url: Optional[str] = None
    res_data: Any = {}
    res_status_code: Optional[int] = None
    res_time: Optional[datetime] = None
    duration: Optional[float] = None
    user_id: Optional[str] = None
    username: Optional[str] = None
