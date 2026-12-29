
import jwt
import pytest

from app.core.config import settings
from app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)


def test_password_is_hashed():
    password = "CapitraTestPassword123!"

    hashed_password = hash_password(password)

    assert hashed_password != password
    assert hashed_password.startswith("$argon2")


def test_correct_password_verifies():
    password = "CapitraTestPassword123!"
    hashed_password = hash_password(password)

    assert verify_password(password, hashed_password) is True


def test_incorrect_password_fails():
    hashed_password = hash_password("CorrectPassword123!")

    assert verify_password("WrongPassword123!", hashed_password) is False


def test_access_token_contains_user_id():
    user_id = "15b57968-7ca9-4ea5-968c-14d334b3bf5e"

    token = create_access_token(user_id)

    payload = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )

    assert payload["sub"] == user_id
    assert "exp" in payload
    assert "iat" in payload


def test_invalid_token_is_rejected():
    invalid_token = "this.is.not.a.valid.jwt"

    with pytest.raises(jwt.InvalidTokenError):
        jwt.decode(
            invalid_token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )


def test_token_signed_with_wrong_secret_is_rejected():
    token = jwt.encode(
        {"sub": "test-user"},
        "incorrect-secret",
        algorithm=settings.jwt_algorithm,
    )

    with pytest.raises(jwt.InvalidTokenError):
        jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
