"""Async job queue using Redis — demonstrates event-driven cloud patterns."""

import json
import uuid
from datetime import datetime, timezone
from enum import Enum

import redis

from app.config import get_settings

settings = get_settings()
QUEUE_NAME = "clouderp:jobs"


class JobType(str, Enum):
    ORDER_CONFIRMATION = "order_confirmation"
    INVENTORY_ALERT = "inventory_alert"
    REPORT_GENERATION = "report_generation"
    EMAIL_NOTIFICATION = "email_notification"


class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


def _get_redis() -> redis.Redis:
    return redis.from_url(settings.redis_url, decode_responses=True)


def enqueue_job(job_type: JobType, payload: dict) -> str:
    job_id = str(uuid.uuid4())
    job = {
        "id": job_id,
        "type": job_type.value,
        "payload": payload,
        "status": JobStatus.PENDING.value,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    r = _get_redis()
    r.hset(f"clouderp:job:{job_id}", mapping={"data": json.dumps(job)})
    r.lpush(QUEUE_NAME, job_id)
    return job_id


def get_job(job_id: str) -> dict | None:
    data = _get_redis().hget(f"clouderp:job:{job_id}", "data")
    return json.loads(data) if data else None


def process_next_job() -> dict | None:
    """Worker: dequeue and process one job (simulated)."""
    r = _get_redis()
    job_id = r.rpop(QUEUE_NAME)
    if not job_id:
        return None

    key = f"clouderp:job:{job_id}"
    raw = r.hget(key, "data")
    if not raw:
        return None

    job = json.loads(raw)
    job["status"] = JobStatus.PROCESSING.value
    r.hset(key, "data", json.dumps(job))

    # Simulate processing
    job["status"] = JobStatus.COMPLETED.value
    job["completed_at"] = datetime.now(timezone.utc).isoformat()
    job["result"] = f"Processed {job['type']} successfully"
    r.hset(key, "data", json.dumps(job))
    return job


def get_queue_length() -> int:
    return _get_redis().llen(QUEUE_NAME)
