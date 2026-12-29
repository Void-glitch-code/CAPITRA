
import uuid
from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import settings
from app.core.security import (
    create_access_token,
    hash_password,
)
from app.db.models.user import User


def test_register_user_success(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": f"{uuid.uuid4().hex}@example.com",
            "password": "SecurePassword123!",
            "full_name": "Test User",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["email"].endswith("@example.com")
    assert data["full_name"] == "Test User"
    assert data["is_active"] is True
    assert "password_hash" not in data


def test_register_duplicate_email(client):
    email = f"{uuid.uuid4().hex}@example.com"

    payload = {
        "email": email,
        "password": "SecurePassword123!",
        "full_name": "Test User",
    }

    first_response = client.post(
        "/api/v1/auth/register",
        json=payload,
    )

    second_response = client.post(
        "/api/v1/auth/register",
        json=payload,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_login_success(client):
    email = f"{uuid.uuid4().hex}@example.com"
    password = "SecurePassword123!"

    client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": password,
            "full_name": "Test User",
        },
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_login_wrong_password(client):
    email = f"{uuid.uuid4().hex}@example.com"

    client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "SecurePassword123!",
            "full_name": "Test User",
        },
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_login_unknown_email(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": f"{uuid.uuid4().hex}@example.com",
            "password": "SecurePassword123!",
        },
    )

    assert response.status_code == 401


def test_current_user_with_valid_token(client, db_session):
    user = User(
        email=f"{uuid.uuid4().hex}@example.com",
        password_hash=hash_password("SecurePassword123!"),
        full_name="Test User",
    )

    db_session.add(user)
    db_session.flush()

    token = create_access_token(str(user.id))

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["id"] == str(user.id)


def test_current_user_without_token(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_current_user_with_invalid_token(client):
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid.token.value"},
    )

    assert response.status_code == 401


def test_current_user_with_expired_token(client):
    now = datetime.now(timezone.utc)

    expired_token = jwt.encode(
        {
            "sub": str(uuid.uuid4()),
            "iat": now - timedelta(hours=2),
            "exp": now - timedelta(hours=1),
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {expired_token}"},
    )

    assert response.status_code == 401


def test_inactive_user_cannot_access_protected_endpoint(
    client,
    db_session,
):
    user = User(
        email=f"{uuid.uuid4().hex}@example.com",
        password_hash=hash_password("SecurePassword123!"),
        full_name="Inactive User",
        is_active=False,
    )

    db_session.add(user)
    db_session.flush()

    token = create_access_token(str(user.id))

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
