import os
from typing import Generator

import pytest
from fastapi.testclient import TestClient


os.environ["LOCAL_DATABASE_URL"] = "sqlite:///:memory:"


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """
    Fixture to provide a TestClient for the FastAPI app.
    """
    from services.api.src.main import app

    with TestClient(app) as test_client:
        yield test_client
