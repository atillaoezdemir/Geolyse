import os
import sys
from typing import Generator

import pytest
from fastapi.testclient import TestClient
from services.api.src.main import app

# Set up environment for testing
sys.path.insert(0, "/Users/umutavc/PycharmProjects/project-geolyse")
os.environ["DATABASE_URL"] = "sqlite:///:memory:"


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """
    Fixture to provide a TestClient for the FastAPI app.
    """
    with TestClient(app) as test_client:
        yield test_client