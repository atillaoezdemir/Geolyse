import os
from types import SimpleNamespace
from typing import Generator

import pytest
from fastapi.testclient import TestClient


os.environ["LOCAL_DATABASE_URL"] = "sqlite:///:memory:"
os.environ["AUTH_JWT_SECRET"] = "test-secret-that-is-at-least-32-bytes-long"


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """
    Fixture to provide a TestClient for the FastAPI app.
    """
    from services.api.src.main import app
    from services.api.src.auth.dependencies import get_current_admin

    app.dependency_overrides[get_current_admin] = lambda: SimpleNamespace(
        id="00000000-0000-0000-0000-000000000001",
        username="test-admin",
    )

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_current_admin, None)
