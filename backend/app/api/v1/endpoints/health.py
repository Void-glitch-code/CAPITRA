
from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.db.session import engine

router = APIRouter()


@router.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    return {
        "status": "healthy",
        "application": "CAPITRA",
    }


@router.get("/ready", tags=["Health"])
def readiness_check() -> dict[str, str]:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "ready",
            "database": "connected",
        }

    except SQLAlchemyError as exc:
        print(f"DATABASE CONNECTION ERROR: {exc!r}")

        raise HTTPException(
            status_code=503,
            detail="Database connection failed. Check backend logs.",
        ) from exc
