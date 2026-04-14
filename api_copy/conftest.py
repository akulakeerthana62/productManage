import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch
from mongomock_motor import AsyncMongoMockClient
from app.main import app


@pytest_asyncio.fixture
async def client():
    """
    Provide an async test client backed by an in-memory MongoDB.

    - mongomock_motor gives a real Motor-compatible async client
      that runs entirely in memory — no real MongoDB needed.
    - We patch every place get_database is called across all services
      so no real connection is ever made.
    - A fresh in-memory database is created per test, so tests are
      completely isolated from each other.
    """
    # Fresh in-memory MongoDB for every single test
    mock_client = AsyncMongoMockClient()
    mock_db = mock_client["test_database"]

    # Patch every module that calls get_database()
    # If you add a new service, add its patch path here too
    patches = [
        patch("app.database.get_database", return_value=mock_db),
        patch("app.services.auth_service.get_database", return_value=mock_db),
        patch("app.services.product_service.get_database", return_value=mock_db),
        patch("app.services.order_service.get_database", return_value=mock_db),
        patch("app.services.analytics_service.get_database", return_value=mock_db),
        patch("app.middleware.auth_middleware.get_database", return_value=mock_db),
    ]

    for p in patches:
        p.start()

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as ac:
            yield ac
    finally:
        for p in patches:
            p.stop()