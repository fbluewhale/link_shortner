import pytest


@pytest.mark.asyncio
async def test_create_short_link(client):
    response = client.post("/api/v1/links/shorten", json={"url": "https://example.com"})
    assert response.status_code == 200
    data = response.json()
    assert "shorten_link" in data
    assert data["url"] == "https://example.com/"


@pytest.mark.asyncio
async def test_redirect_short_link(client):
    # Create first
    response = client.post("/api/v1/links/shorten", json={"url": "https://example.com"})
    code = response.json()["shorten_link"]

    # Redirect
    response = client.get(f"/api/v1/links/{code}", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "https://example.com/"


@pytest.mark.asyncio
async def test_stats_short_link(client):
    # Create first
    response = client.post("/api/v1/links/shorten", json={"url": "https://example.com"})
    code = response.json()["shorten_link"]

    # Get stats
    response = client.get(f"/api/v1/links/stats/{code}")
    assert response.status_code == 200
    data = response.json()
    assert data["shorten_link"] == code
    assert data["url"] == "https://example.com/"
    assert data["count"] == 0  # Before redirect
    assert data["views"] == 0


@pytest.mark.asyncio
async def test_stats_short_link_with_views_source(client, db_session):
    # Create first
    response = client.post("/api/v1/links/shorten", json={"url": "https://example.com"})
    code = response.json()["shorten_link"]

    # Redirect to create a view
    client.get(f"/api/v1/links/{code}", follow_redirects=False)

    # Manually run the background task
    from src.services.link_shortner import service as link_service
    link = link_service.get_link_by_short_code(db_session, code)
    link_service.record_view_and_increment_background(link.id, "testclient", db_session)

    # Get stats with count_source=views
    response = client.get(f"/api/v1/links/stats/{code}?count_source=views")
    assert response.status_code == 200
    data = response.json()
    assert data["shorten_link"] == code
    assert data["url"] == "https://example.com/"
    assert data["count"] == 1  # From views count
    assert data["views"] == 1


@pytest.mark.asyncio
async def test_stats_short_link_with_link_source(client, db_session):
    # Create first
    response = client.post("/api/v1/links/shorten", json={"url": "https://example.com"})
    code = response.json()["shorten_link"]

    # Redirect to create a view
    client.get(f"/api/v1/links/{code}", follow_redirects=False)

    # Manually run the background task
    from src.services.link_shortner import service as link_service
    link = link_service.get_link_by_short_code(db_session, code)
    link_service.record_view_and_increment_background(link.id, "testclient", db_session)

    # Get stats with count_source=link (explicit)
    response = client.get(f"/api/v1/links/stats/{code}?count_source=link")
    assert response.status_code == 200
    data = response.json()
    assert data["shorten_link"] == code
    assert data["url"] == "https://example.com/"
    assert data["count"] == 1  # From link.count
    assert data["views"] == 0  # DB query avoided


def test_redirect_and_stats(client, db_session):
    # Create
    response = client.post("/api/v1/links/shorten", json={"url": "https://example.com"})
    code = response.json()["shorten_link"]

    # Redirect
    client.get(f"/api/v1/links/{code}", follow_redirects=False)

    # Manually run the background task since TestClient doesn't execute background tasks
    from src.services.link_shortner import service as link_service
    link = link_service.get_link_by_short_code(db_session, code)
    if link:
        link_service.record_view_and_increment_background(link.id, "testclient", db_session)
    else:
        # Debug: check all links
        from src.models.links.models import Link
        links = db_session.query(Link).all()
        print(f"DB URL: {db_session.bind.url}")
        print(f"All links: {[l.shorten_link for l in links]}")
        print(f"Looking for code: {code}")
        raise AssertionError("Link not found")

    # Get stats
    response = client.get(f"/api/v1/links/stats/{code}")
    data = response.json()
    assert data["count"] == 1
    assert data["views"] == 0  # DB query avoided for default link source