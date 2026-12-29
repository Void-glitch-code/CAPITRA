
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.repositories.user import UserRepository
from app.db.models.user import User


class DuplicateEmailError(Exception):
    pass


def register_user(
    db: Session,
    email: str,
    password: str,
    full_name: str,
) -> User:

    normalized_email = email.strip().lower()
    normalized_name = full_name.strip()

    existing_user = UserRepository.get_by_email(
        db,
        normalized_email,
    )

    if existing_user:
        raise DuplicateEmailError("Email already registered")

    hashed_password = hash_password(password)

    try:
        user = UserRepository.create(
            db=db,
            email=normalized_email,
            password_hash=hashed_password,
            full_name=normalized_name,
        )

        db.commit()
        db.refresh(user)

        return user

    except IntegrityError as exc:
        db.rollback()

        constraint_name = getattr(
            getattr(exc.orig, "diag", None),
            "constraint_name",
            None,
        )

        if constraint_name == "uq_users_email":
            raise DuplicateEmailError(
                "Email already registered"
            ) from exc

        raise

    except Exception:
        db.rollback()
        raise
