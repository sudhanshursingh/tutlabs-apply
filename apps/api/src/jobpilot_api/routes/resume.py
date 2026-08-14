import json
import os
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from jobpilot_core.db.database import get_db
from jobpilot_core.services.resume_service import ResumeService
from jobpilot_core.models.models import ResumeVersionModel

router = APIRouter(prefix="/api/resume", tags=["Resume"])

class ResumeGenerateRequest(BaseModel):
    candidate_id: str
    job_id: str

class ResumeVersionResponseSchema(BaseModel):
    id: str
    candidate_id: str
    job_id: str
    variant_used: str
    pdf_path: str
    integrity_status: str
    integrity_violations: List[str]

@router.post("/generate", response_model=ResumeVersionResponseSchema)
async def generate_resume(
    req: ResumeGenerateRequest,
    db: AsyncSession = Depends(get_db)
):
    try:
        version_model, payload = await ResumeService.generate_tailored_resume(
            db, candidate_id=req.candidate_id, job_id=req.job_id
        )
        violations = json.loads(version_model.integrity_violations) if isinstance(version_model.integrity_violations, str) else version_model.integrity_violations
        return ResumeVersionResponseSchema(
            id=version_model.id,
            candidate_id=version_model.candidate_id,
            job_id=version_model.job_id,
            variant_used=version_model.variant_used,
            pdf_path=version_model.pdf_path,
            integrity_status=version_model.integrity_status,
            integrity_violations=violations
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{resume_id}", response_model=ResumeVersionResponseSchema)
async def get_resume_version(
    resume_id: str,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ResumeVersionModel).where(ResumeVersionModel.id == resume_id)
    res = await db.execute(stmt)
    version_model = res.scalar_one_or_none()
    if not version_model:
        raise HTTPException(status_code=404, detail="Resume version not found")

    violations = json.loads(version_model.integrity_violations) if isinstance(version_model.integrity_violations, str) else version_model.integrity_violations
    return ResumeVersionResponseSchema(
        id=version_model.id,
        candidate_id=version_model.candidate_id,
        job_id=version_model.job_id,
        variant_used=version_model.variant_used,
        pdf_path=version_model.pdf_path,
        integrity_status=version_model.integrity_status,
        integrity_violations=violations
    )

@router.get("/{resume_id}/download")
async def download_resume_pdf(
    resume_id: str,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ResumeVersionModel).where(ResumeVersionModel.id == resume_id)
    res = await db.execute(stmt)
    version_model = res.scalar_one_or_none()
    if not version_model or not version_model.pdf_path or not os.path.exists(version_model.pdf_path):
        raise HTTPException(status_code=404, detail="Resume PDF file not found")

    return FileResponse(
        path=version_model.pdf_path,
        filename=os.path.basename(version_model.pdf_path),
        media_type="application/pdf"
    )
