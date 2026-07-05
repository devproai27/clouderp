"""12-Factor App: configuration from environment variables."""

from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Application
    app_name: str = "CloudERP"
    app_version: str = "1.0.0"
    debug: bool = False
    api_prefix: str = "/api/v1"

    # Database (MySQL)
    database_url: str = "mysql+pymysql://clouderp:clouderp_secret@localhost:3306/clouderp"

    # Redis (caching & message queue)
    redis_url: str = "redis://localhost:6379/0"
    cache_ttl: int = 300

    # JWT Authentication
    jwt_secret_key: str = "change-me-in-production-use-secrets-manager"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60

    # Cloud Storage (S3-compatible abstraction)
    storage_backend: str = "local"  # local | s3
    storage_bucket: str = "clouderp-uploads"
    storage_local_path: str = "/tmp/clouderp-storage"
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_region: str = "us-east-1"
    s3_endpoint_url: str = ""

    # Multi-tenancy
    default_tenant_id: str = "tenant-demo"

    # CORS
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()
