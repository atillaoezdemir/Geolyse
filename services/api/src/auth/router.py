from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from packages.core.db.models.AdminUser import AdminUser
from services.api.src.auth.config import AuthSettings, get_auth_settings
from services.api.src.auth.dependencies import get_current_admin, get_db_session, unauthorized
from services.api.src.auth.rate_limit import login_rate_limiter
from services.api.src.auth.schemas import (
    AccessTokenResponse,
    AdminProfileUpdateRequest,
    AdminResponse,
    PasswordChangeRequest,
)
from services.api.src.auth.services import AuthenticationError
from services.api.src.auth.services import PasswordChangeError
from services.api.src.auth.services import change_password
from services.api.src.auth.services import login as login_admin
from services.api.src.auth.services import logout as logout_admin
from services.api.src.auth.services import refresh as refresh_admin
from services.api.src.auth.services import update_profile


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=AccessTokenResponse)
def login(
    request: Request,
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_db_session),
) -> AccessTokenResponse:
    client_host = request.client.host if request.client is not None else "unknown"
    client_key = f"{client_host}:{form_data.username.strip().casefold()}"
    retry_after = login_rate_limiter.retry_after(client_key)
    if retry_after is not None:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many login attempts",
            headers={"Retry-After": str(retry_after)},
        )

    settings = get_auth_settings()
    try:
        tokens = login_admin(session, form_data.username, form_data.password, settings)
    except AuthenticationError as exc:
        login_rate_limiter.record_failure(client_key)
        raise unauthorized() from exc

    login_rate_limiter.reset(client_key)
    _set_refresh_cookie(response, tokens.refresh_token, settings)
    return AccessTokenResponse(
        access_token=tokens.access_token,
        expires_in=tokens.access_expires_in,
    )


@router.post("/refresh", response_model=AccessTokenResponse)
def refresh(
    request: Request,
    response: Response,
    session: Session = Depends(get_db_session),
) -> AccessTokenResponse:
    settings = get_auth_settings()
    refresh_token = request.cookies.get(settings.refresh_cookie_name)
    if not refresh_token:
        raise unauthorized()

    try:
        tokens = refresh_admin(session, refresh_token, settings)
    except AuthenticationError as exc:
        _clear_refresh_cookie(response, settings)
        raise unauthorized() from exc

    _set_refresh_cookie(response, tokens.refresh_token, settings)
    return AccessTokenResponse(
        access_token=tokens.access_token,
        expires_in=tokens.access_expires_in,
    )


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    response_model=None,
)
def logout(
    request: Request,
    response: Response,
    session: Session = Depends(get_db_session),
) -> None:
    settings = get_auth_settings()
    refresh_token = request.cookies.get(settings.refresh_cookie_name)
    if refresh_token:
        logout_admin(session, refresh_token, settings)
    _clear_refresh_cookie(response, settings)


@router.get("/me", response_model=AdminResponse)
def me(admin_user: AdminUser = Depends(get_current_admin)) -> AdminResponse:
    return _admin_response(admin_user)


@router.patch("/me", response_model=AdminResponse)
def update_me(
    payload: AdminProfileUpdateRequest,
    admin_user: AdminUser = Depends(get_current_admin),
    session: Session = Depends(get_db_session),
) -> AdminResponse:
    values = payload.dict(exclude_unset=True)
    return _admin_response(update_profile(session, admin_user, **values))


@router.post(
    "/me/password",
    status_code=status.HTTP_204_NO_CONTENT,
    response_model=None,
)
def update_password(
    payload: PasswordChangeRequest,
    response: Response,
    admin_user: AdminUser = Depends(get_current_admin),
    session: Session = Depends(get_db_session),
) -> None:
    try:
        change_password(
            session,
            admin_user,
            current_password=payload.current_password,
            new_password=payload.new_password,
        )
    except PasswordChangeError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    _clear_refresh_cookie(response, get_auth_settings())


def _admin_response(admin_user: AdminUser) -> AdminResponse:
    return AdminResponse(
        id=admin_user.id,
        username=admin_user.username,
        email=admin_user.email,
        first_name=admin_user.first_name,
        last_name=admin_user.last_name,
        created_at=admin_user.created_at,
    )


def _set_refresh_cookie(response: Response, token: str, settings: AuthSettings) -> None:
    response.set_cookie(
        key=settings.refresh_cookie_name,
        value=token,
        max_age=settings.refresh_token_days * 24 * 60 * 60,
        path="/auth",
        secure=settings.refresh_cookie_secure,
        httponly=True,
        samesite="lax",
    )


def _clear_refresh_cookie(response: Response, settings: AuthSettings) -> None:
    response.delete_cookie(
        key=settings.refresh_cookie_name,
        path="/auth",
        secure=settings.refresh_cookie_secure,
        httponly=True,
        samesite="lax",
    )
