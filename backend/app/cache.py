"""Redis caching layer — demonstrates cloud-native performance patterns."""

import json
from typing import Any

import redis

from app.config import get_settings

settings = get_settings()

_redis_client: redis.Redis | None = None


def get_redis() -> redis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(settings.redis_url, decode_responses=True)
    return _redis_client


def cache_get(key: str) -> Any | None:
    try:
        data = get_redis().get(key)
        return json.loads(data) if data else None
    except (redis.RedisError, json.JSONDecodeError):
        return None


def cache_set(key: str, value: Any, ttl: int | None = None) -> bool:
    try:
        get_redis().setex(key, ttl or settings.cache_ttl, json.dumps(value))
        return True
    except redis.RedisError:
        return False


def cache_delete(key: str) -> bool:
    try:
        get_redis().delete(key)
        return True
    except redis.RedisError:
        return False


def cache_invalidate_pattern(pattern: str) -> int:
    try:
        r = get_redis()
        keys = r.keys(pattern)
        if keys:
            return r.delete(*keys)
        return 0
    except redis.RedisError:
        return 0
