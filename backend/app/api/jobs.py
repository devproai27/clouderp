"""Background job worker API — demonstrates async processing."""

from fastapi import APIRouter, Depends

from app.middleware.auth import get_current_user
from app.models import User
from app.queue import process_next_job, get_job, get_queue_length

router = APIRouter(prefix="/jobs", tags=["Background Jobs"])


@router.get("/queue")
def queue_status(current_user: User = Depends(get_current_user)):
    return {"queue_length": get_queue_length()}


@router.post("/process")
def process_job(current_user: User = Depends(get_current_user)):
    job = process_next_job()
    if not job:
        return {"message": "No jobs in queue"}
    return job


@router.get("/{job_id}")
def get_job_status(job_id: str, current_user: User = Depends(get_current_user)):
    job = get_job(job_id)
    if not job:
        return {"error": "Job not found"}
    return job
