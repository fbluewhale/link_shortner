from fastapi import APIRouter, Depends, HTTPException, Request, BackgroundTasks, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from src.extensions import get_db_session
from src.services.link_shortner import service as link_service
from src.schemas.link_shortner.response import CreateLinkRequest, CreateLinkResponse, StatsResponse


router_v1 = APIRouter(prefix="/api/v1/links", tags=["links"])


@router_v1.post("/shorten", response_model=CreateLinkResponse)
def create_link(payload: CreateLinkRequest, db: Session = Depends(get_db_session)):
    try:
        link = link_service.create_link(db, str(payload.url), payload.expire_time)
    except RuntimeError:
        raise HTTPException(status_code=500, detail={"msg": "could not generate unique short code"})

    return CreateLinkResponse(
        id=link.id,
        url=link.url,
        shorten_link=link.shorten_link,
        expire_time=link.expire_time,
        count=link.count,
    )


@router_v1.get("/{short_code}")
def redirect_short_code(short_code: str, request: Request, db: Session = Depends(get_db_session), background_tasks: BackgroundTasks = None):
    """Redirect to the original URL for given short_code and record a view."""
    # Get client IP
    try:
        client_ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "")
    except Exception:
        client_ip = ""

    link = link_service.get_link_for_redirect(db, short_code, client_ip)

    # Record view in background
    background_tasks.add_task(link_service.record_view_and_increment_background, link.id, client_ip)

    return RedirectResponse(url=link.url)


@router_v1.get("/stats/{short_code}", response_model=StatsResponse)
def stats(short_code: str, count_source: str = Query("link", enum=["link", "views"]), db: Session = Depends(get_db_session)):
    link = link_service.get_link_by_short_code(db, short_code)
    if not link:
        raise HTTPException(status_code=404, detail={"msg": "short code not found"})

    stats_data = link_service.get_stats(db, link, count_source)

    return StatsResponse(**stats_data)
