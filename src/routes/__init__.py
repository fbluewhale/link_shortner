from fastapi import APIRouter
from src.schemas.general.error import BaseError


router = APIRouter(responses={404: {"description": "Not found", "model": BaseError}})

from .link_shortner.Links.endpoint import router_v1 as links_router_v1
router.include_router(links_router_v1)


