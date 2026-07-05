"""Cloud storage abstraction — swap local / S3 without changing business logic."""

import os
import uuid
from abc import ABC, abstractmethod
from pathlib import Path

from app.config import get_settings

settings = get_settings()


class StorageBackend(ABC):
    @abstractmethod
    def upload(self, filename: str, content: bytes, content_type: str) -> str:
        pass

    @abstractmethod
    def download(self, key: str) -> bytes:
        pass

    @abstractmethod
    def delete(self, key: str) -> bool:
        pass

    @abstractmethod
    def get_url(self, key: str) -> str:
        pass


class LocalStorage(StorageBackend):
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def upload(self, filename: str, content: bytes, content_type: str) -> str:
        key = f"{uuid.uuid4().hex}_{filename}"
        path = self.base_path / key
        path.write_bytes(content)
        return key

    def download(self, key: str) -> bytes:
        return (self.base_path / key).read_bytes()

    def delete(self, key: str) -> bool:
        path = self.base_path / key
        if path.exists():
            path.unlink()
            return True
        return False

    def get_url(self, key: str) -> str:
        return f"/api/v1/storage/{key}"


class S3Storage(StorageBackend):
    """S3-compatible storage (AWS S3, MinIO, DigitalOcean Spaces, etc.)."""

    def __init__(self):
        import boto3

        kwargs = {
            "aws_access_key_id": settings.aws_access_key_id,
            "aws_secret_access_key": settings.aws_secret_access_key,
            "region_name": settings.aws_region,
        }
        if settings.s3_endpoint_url:
            kwargs["endpoint_url"] = settings.s3_endpoint_url

        self.client = boto3.client("s3", **kwargs)
        self.bucket = settings.storage_bucket

    def upload(self, filename: str, content: bytes, content_type: str) -> str:
        key = f"{uuid.uuid4().hex}_{filename}"
        self.client.put_object(
            Bucket=self.bucket, Key=key, Body=content, ContentType=content_type
        )
        return key

    def download(self, key: str) -> bytes:
        response = self.client.get_object(Bucket=self.bucket, Key=key)
        return response["Body"].read()

    def delete(self, key: str) -> bool:
        self.client.delete_object(Bucket=self.bucket, Key=key)
        return True

    def get_url(self, key: str) -> str:
        return self.client.generate_presigned_url(
            "get_object", Params={"Bucket": self.bucket, "Key": key}, ExpiresIn=3600
        )


def get_storage() -> StorageBackend:
    if settings.storage_backend == "s3":
        return S3Storage()
    return LocalStorage(settings.storage_local_path)
