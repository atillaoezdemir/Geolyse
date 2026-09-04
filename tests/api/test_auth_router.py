from __future__ import annotations

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from packages.core.db.models.AdminUser import AdminUser
from packages.core.db.models.Base import Base
from services.api.src.auth.config import get_auth_settings
from services.api.src.auth.dependencies import get_db_session
from services.api.src.auth.security import hash_password


@pytest.fixture
def auth_client(monkeypatch: pytest.MonkeyPatch) -> Generator[TestClient, None, None]:
    monkeypatch.setenv("AUTH_JWT_SECRET", "test-secret-that-is-at-least-32-bytes-long")
    monkeypatch.setenv("AUTH_REFRESH_COOKIE_SECURE", "false")

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    testing_session = sessionmaker(bind=engine, expire_on_commit=False)
    db_session = testing_session()
    db_session.add(AdminUser(
        username="admin",
        password_hash=hash_password("correct horse battery staple"),
        singleton_key=1,
    ))
    db_session.commit()

    from services.api.src.main import app

    def override_db_session() -> Generator[Session, None, None]:
        yield db_session
        db_session.commit()

    app.dependency_overrides[get_db_session] = override_db_session
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db_session, None)
        db_session.close()
        Base.metadata.drop_all(engine)
        engine.dispose()


def test_application_routes_require_bearer_token(auth_client: TestClient) -> None:
    response = auth_client.get("/projects/")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"

    history_response = auth_client.get(
        "/reports/projects/12345678-1234-5678-1234-567812345678/score-history"
    )
    assert history_response.status_code == 401
    assert history_response.headers["www-authenticate"] == "Bearer"


def test_login_me_refresh_and_logout(auth_client: TestClient) -> None:
    login_response = auth_client.post(
        "/auth/login",
        data={"username": "admin", "password": "correct horse battery staple"},
    )

    assert login_response.status_code == 200
    login_payload = login_response.json()
    assert login_payload["token_type"] == "bearer"
    assert login_payload["expires_in"] == 900
    assert "geolyse_refresh" in auth_client.cookies

    me_response = auth_client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {login_payload['access_token']}"},
    )
    assert me_response.status_code == 200
    assert me_response.json()["username"] == "admin"
    assert me_response.json()["email"] is None
    assert "created_at" in me_response.json()
    assert "password_hash" not in me_response.json()
    assert "token_version" not in me_response.json()

    profile_response = auth_client.patch(
        "/auth/me",
        headers={"Authorization": f"Bearer {login_payload['access_token']}"},
        json={"email": "  ADMIN@Example.COM "},
    )
    assert profile_response.status_code == 200
    assert profile_response.json()["email"] == "admin@example.com"

    old_refresh_token = auth_client.cookies["geolyse_refresh"]
    refresh_response = auth_client.post("/auth/refresh")
    assert refresh_response.status_code == 200
    assert auth_client.cookies["geolyse_refresh"] != old_refresh_token

    logout_response = auth_client.post("/auth/logout")
    assert logout_response.status_code == 204
    assert "geolyse_refresh" not in auth_client.cookies
    assert auth_client.post("/auth/refresh").status_code == 401


def test_profile_rejects_invalid_email(auth_client: TestClient) -> None:
    login_response = auth_client.post(
        "/auth/login",
        data={"username": "admin", "password": "correct horse battery staple"},
    )

    response = auth_client.patch(
        "/auth/me",
        headers={"Authorization": f"Bearer {login_response.json()['access_token']}"},
        json={"email": "not-an-email"},
    )

    assert response.status_code == 422


def test_profile_patch_is_partial_and_normalizes_values(auth_client: TestClient) -> None:
    login_response = auth_client.post(
        "/auth/login",
        data={"username": "admin", "password": "correct horse battery staple"},
    )
    headers = {"Authorization": f"Bearer {login_response.json()['access_token']}"}

    email_response = auth_client.patch(
        "/auth/me",
        headers=headers,
        json={"email": "  ADMIN@Example.COM "},
    )
    assert email_response.status_code == 200
    assert email_response.json()["username"] == "admin"
    assert email_response.json()["email"] == "admin@example.com"

    username_response = auth_client.patch(
        "/auth/me",
        headers=headers,
        json={
            "username": "  geolyse-admin  ",
            "first_name": "  Yusuf Eren  ",
            "last_name": "  Colak  ",
        },
    )
    assert username_response.status_code == 200
    assert username_response.json()["username"] == "geolyse-admin"
    assert username_response.json()["email"] == "admin@example.com"
    assert username_response.json()["first_name"] == "Yusuf Eren"
    assert username_response.json()["last_name"] == "Colak"


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"email": None},
        {"username": None},
        {"username": "   "},
        {"username": "x" * 101},
        {"is_active": False},
        {"token_version": 99},
    ],
)
def test_profile_rejects_empty_null_invalid_and_protected_updates(
    auth_client: TestClient,
    payload: dict[str, object],
) -> None:
    login_response = auth_client.post(
        "/auth/login",
        data={"username": "admin", "password": "correct horse battery staple"},
    )

    response = auth_client.patch(
        "/auth/me",
        headers={"Authorization": f"Bearer {login_response.json()['access_token']}"},
        json=payload,
    )

    assert response.status_code == 422
    me_response = auth_client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {login_response.json()['access_token']}"},
    )
    assert me_response.json()["username"] == "admin"


def test_change_password_revokes_sessions_and_allows_new_login(auth_client: TestClient) -> None:
    login_response = auth_client.post(
        "/auth/login",
        data={"username": "admin", "password": "correct horse battery staple"},
    )
    old_access_token = login_response.json()["access_token"]

    response = auth_client.post(
        "/auth/me/password",
        headers={"Authorization": f"Bearer {old_access_token}"},
        json={
            "current_password": "correct horse battery staple",
            "new_password": "an entirely different secure password",
            "new_password_confirmation": "an entirely different secure password",
        },
    )

    assert response.status_code == 204
    assert "geolyse_refresh" not in auth_client.cookies
    assert auth_client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {old_access_token}"},
    ).status_code == 401
    assert auth_client.post("/auth/refresh").status_code == 401
    assert auth_client.post(
        "/auth/login",
        data={"username": "admin", "password": "correct horse battery staple"},
    ).status_code == 401
    assert auth_client.post(
        "/auth/login",
        data={"username": "admin", "password": "an entirely different secure password"},
    ).status_code == 200


@pytest.mark.parametrize(
    ("payload", "expected_status"),
    [
        (
            {
                "current_password": "incorrect current password",
                "new_password": "an entirely different secure password",
                "new_password_confirmation": "an entirely different secure password",
            },
            400,
        ),
        (
            {
                "current_password": "correct horse battery staple",
                "new_password": "an entirely different secure password",
                "new_password_confirmation": "a mismatching secure password",
            },
            422,
        ),
        (
            {
                "current_password": "correct horse battery staple",
                "new_password": "short",
                "new_password_confirmation": "short",
            },
            422,
        ),
        (
            {
                "current_password": "correct horse battery staple",
                "new_password": "correct horse battery staple",
                "new_password_confirmation": "correct horse battery staple",
            },
            400,
        ),
    ],
)
def test_rejected_password_change_preserves_credentials(
    auth_client: TestClient,
    payload: dict[str, str],
    expected_status: int,
) -> None:
    login_response = auth_client.post(
        "/auth/login",
        data={"username": "admin", "password": "correct horse battery staple"},
    )

    response = auth_client.post(
        "/auth/me/password",
        headers={"Authorization": f"Bearer {login_response.json()['access_token']}"},
        json=payload,
    )

    assert response.status_code == expected_status
    assert auth_client.post("/auth/refresh").status_code == 200
    assert auth_client.post(
        "/auth/login",
        data={"username": "admin", "password": "correct horse battery staple"},
    ).status_code == 200


def test_login_rejects_invalid_password(auth_client: TestClient) -> None:
    response = auth_client.post(
        "/auth/login",
        data={"username": "admin", "password": "wrong-password"},
    )

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_refresh_token_reuse_revokes_session(auth_client: TestClient) -> None:
    settings = get_auth_settings()
    login_response = auth_client.post(
        "/auth/login",
        data={"username": "admin", "password": "correct horse battery staple"},
    )
    assert login_response.status_code == 200
    old_refresh_token = auth_client.cookies[settings.refresh_cookie_name]

    assert auth_client.post("/auth/refresh").status_code == 200
    current_refresh_token = auth_client.cookies[settings.refresh_cookie_name]

    auth_client.cookies.clear()
    auth_client.cookies.set(settings.refresh_cookie_name, old_refresh_token, path="/auth")
    assert auth_client.post("/auth/refresh").status_code == 401

    auth_client.cookies.clear()
    auth_client.cookies.set(settings.refresh_cookie_name, current_refresh_token, path="/auth")
    assert auth_client.post("/auth/refresh").status_code == 401
