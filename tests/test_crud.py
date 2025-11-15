import pytest
from sqlalchemy.orm import Session

from src.models.crud import link
from src.models.links.models import Link


def test_create_link(db_session):
    link_obj = link.create(db_session, obj_in={"url": "https://example.com", "shorten_link": "test123"})
    assert link_obj.url == "https://example.com"
    assert link_obj.shorten_link == "test123"
    db_session.delete(link_obj)
    db_session.commit()


def test_get_link_by_shorten_link(db_session):
    # Create
    link_obj = link.create(db_session, obj_in={"url": "https://example.com", "shorten_link": "test123"})
    # Get
    retrieved = link.get_by_shorten_link(db_session, shorten_link="test123")
    assert retrieved is not None
    assert retrieved.url == "https://example.com"
    # Clean up
    db_session.delete(link_obj)
    db_session.commit()