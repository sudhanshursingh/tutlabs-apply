import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from jobpilot_core.db.database import get_db
from jobpilot_core.services.job_service import JobService
from jobpilot_core.schemas.schemas import JobSchema

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])

class JobIngestRequest(BaseModel):
    source: str = "direct_ats"
    raw_payload: dict

@router.post("/ingest", response_model=JobSchema)
async def ingest_job(
    req: JobIngestRequest,
    db: AsyncSession = Depends(get_db)
):
    job = await JobService.ingest_raw_job(db, raw_payload=req.raw_payload, source=req.source)
    skills = json.loads(job.required_skills) if isinstance(job.required_skills, str) else job.required_skills
    return JobSchema(
        id=job.id,
        source=job.source,
        source_job_id=job.source_job_id,
        source_url=job.source_url,
        title=job.title,
        company_name=job.company_name,
        company_domain=job.company_domain,
        location=job.location,
        remote_type=job.remote_type,
        experience_min=job.experience_min,
        experience_max=job.experience_max,
        salary_min=job.salary_min,
        salary_max=job.salary_max,
        description=job.description,
        required_skills=skills,
        employment_type=job.employment_type,
        status=job.status
    )

@router.get("", response_model=List[JobSchema])
async def list_jobs(
    include_duplicates: bool = Query(False, description="Include jobs flagged as duplicates"),
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    jobs = await JobService.get_jobs(db, include_duplicates=include_duplicates, status=status)
    result = []
    for job in jobs:
        skills = json.loads(job.required_skills) if isinstance(job.required_skills, str) else job.required_skills
        result.append(
            JobSchema(
                id=job.id,
                source=job.source,
                source_job_id=job.source_job_id,
                source_url=job.source_url,
                title=job.title,
                company_name=job.company_name,
                company_domain=job.company_domain,
                location=job.location,
                remote_type=job.remote_type,
                experience_min=job.experience_min,
                experience_max=job.experience_max,
                salary_min=job.salary_min,
                salary_max=job.salary_max,
                description=job.description,
                required_skills=skills,
                employment_type=job.employment_type,
                status=job.status
            )
        )
    return result

@router.get("/{job_id}", response_model=JobSchema)
async def get_job_by_id(
    job_id: str,
    db: AsyncSession = Depends(get_db)
):
    job = await JobService.get_job_by_id(db, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    skills = json.loads(job.required_skills) if isinstance(job.required_skills, str) else job.required_skills
    return JobSchema(
        id=job.id,
        source=job.source,
        source_job_id=job.source_job_id,
        source_url=job.source_url,
        title=job.title,
        company_name=job.company_name,
        company_domain=job.company_domain,
        location=job.location,
        remote_type=job.remote_type,
        experience_min=job.experience_min,
        experience_max=job.experience_max,
        salary_min=job.salary_min,
        salary_max=job.salary_max,
        description=job.description,
        required_skills=skills,
        employment_type=job.employment_type,
        status=job.status
    )
