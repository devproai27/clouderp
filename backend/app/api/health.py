"""Health checks for cloud orchestration (Kubernetes, ECS, etc.)."""

from fastapi import APIRouter
from sqlalchemy import text

from app.config import get_settings
from app.database import engine
from app.cache import get_redis
from app.schemas import HealthResponse

router = APIRouter(tags=["Health"])
settings = get_settings()


@router.get("/health", response_model=HealthResponse)
def health_check():
    db_status = "healthy"
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        db_status = "unhealthy"

    redis_status = "healthy"
    try:
        get_redis().ping()
    except Exception:
        redis_status = "unhealthy"

    overall = "healthy" if db_status == "healthy" and redis_status == "healthy" else "degraded"

    return HealthResponse(
        status=overall,
        version=settings.app_version,
        database=db_status,
        redis=redis_status,
        storage=settings.storage_backend,
    )


@router.get("/ready")
def readiness():
    """Kubernetes readiness probe."""
    return health_check()
