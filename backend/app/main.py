
from fastapi import FastAPI

from app.api.v1.router import api_router

app = FastAPI(
    title="CAPITRA API",
    description="Financial education and virtual investing platform.",
    version="0.1.0",
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Root"])
async def root() -> dict[str, str]:
    return {
        "application": "CAPITRA",
        "message": "Welcome to CAPITRA API",
    }
