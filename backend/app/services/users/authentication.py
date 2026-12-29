from sqlalchemy.orm import Session

from app.core.security import verify_password
from app.db.models.user import User
from app.db.repositories.user import UserRepository


class InvalidCredentialsError(Exception):
    pass


def authenticate_user(
    db: Session,
    email: str,
    password: str,
) -> User:

    normalized_email = email.strip().lower()

    user = UserRepository.get_by_email(
        db,
        normalized_email,
    )

    if user is None:
        raise InvalidCredentialsError("Invalid email or password")

    if not verify_password(password, user.password_hash):
        raise InvalidCredentialsError("Invalid email or password")

    if not user.is_active:
        raise InvalidCredentialsError("Invalid email or password")

    return user
