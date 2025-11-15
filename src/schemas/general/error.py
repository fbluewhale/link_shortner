from pydantic import BaseModel
from typing import Optional


class BaseErrorInstance(BaseModel):
    msg: Optional[str] = None

    class Config:
        arbitrary_types_allowed = True


class BaseError(BaseModel):
    detail: BaseErrorInstance

    class Config:
        arbitrary_types_allowed = True
