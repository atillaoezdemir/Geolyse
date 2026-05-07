import os
from typing import Generator
from services.api.src.main import app
import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite:///:memory:"

@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """
    Fixture to provide a TestClient for the FastAPI app.
    """
    with TestClient(app) as test_client:
        yield test_client