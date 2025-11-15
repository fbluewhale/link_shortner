import pytest
from sqlalchemy.orm import Session

from src.services.link_shortner import service


def test_create_link_service(db_session):
    link_obj = service.create_link(db_session, "https://example.com")
    assert link_obj.url == "https://example.com"
    assert len(link_obj.shorten_link) > 0
    # Clean up
    db_session.delete(link_obj)
    db_session.commit()


def test_get_link_by_short_code(db_session):
    link_obj = service.create_link(db_session, "https://example.com")
    retrieved = service.get_link_by_short_code(db_session, link_obj.shorten_link)
    assert retrieved is not None
    assert retrieved.id == link_obj.id
    # Clean up
    db_session.delete(link_obj)
    db_session.commit()