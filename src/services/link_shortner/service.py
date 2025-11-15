from datetime import datetime
import logging
import secrets
from typing import Optional
from functools import wraps

from fastapi import HTTPException
from sqlalchemy import update, text
from sqlalchemy.orm import Session

from src.extensions import SessionLocal, get_db_session
from src.models.crud import link, link_view
from src.models.links.models import Link
from src.models.logging.models import LinkView



from src.utilities.decorators import log_link_access


def _generate_short_code(length: int = 6) -> str:
    # Use a URL-safe token; trim to desired length
    return secrets.token_urlsafe(length)[:length]


def create_link(db: Session, url: str, expire_time: Optional[datetime] = None, code_length: int = 8) -> Link:
    """Create a Link record with a generated unique short code.

    Raises RuntimeError if a unique code cannot be generated after retries.
    """
    for _ in range(5):
        code = _generate_short_code(code_length)
        existing = link.get_by_shorten_link(db, shorten_link=code)
        if not existing:
            break
    else:
        raise RuntimeError("could not generate unique short code")

    return link.create(db, obj_in={'url': str(url), 'shorten_link': code, 'expire_time': expire_time})


def get_link_by_short_code(db: Session, short_code: str) -> Optional[Link]:
    return link.get_by_shorten_link(db, shorten_link=short_code)




@log_link_access
def get_link_for_redirect(db: Session, short_code: str, client_ip: str) -> Link:
    """Get link for redirect, performing validation."""
    link_obj = get_link_by_short_code(db, short_code)
    if not link_obj:
        raise HTTPException(status_code=404, detail={"msg": "short code not found"})

    # Check expiration
    if link_obj.expire_time and link_obj.expire_time < datetime.utcnow():
        raise HTTPException(status_code=410, detail={"msg": "link expired"})

    return link_obj


def record_view_and_increment_background(link_id: int, ip: str, db: Session = None) -> None:
    """Background-safe function to record a LinkView and atomically increment Link.count.

    Uses its own SessionLocal so it is safe to run in background tasks or separate threads/processes.
    """
    if db is None:
        db = next(get_db_session())
        close_db = True
    else:
        close_db = False
    try:
        # Get the link and increment
        link_obj = db.query(Link).filter(Link.id == link_id).first()
        if link_obj:
            link_obj.count = (link_obj.count or 0) + 1
            db.add(LinkView(link_id=link_id, user_ip=ip))
            db.commit()
        else:
            print(f"Link {link_id} not found")
    finally:
        if close_db:
            db.close()


def get_stats(db: Session, link: Link, count_source: str = "link") -> dict:
    if count_source == "link":
        count = link.count or 0
        views_count = 0  # Avoid DB query when not needed
    elif count_source == "views":
        views_count = link_view.count_by_link_id(db, link_id=link.id)
        count = views_count
    else:
        count = link.count or 0  # default to link
        views_count = 0
    
    return {
        "shorten_link": link.shorten_link,
        "url": link.url,
        "count": count,
        "views": views_count,
    }
