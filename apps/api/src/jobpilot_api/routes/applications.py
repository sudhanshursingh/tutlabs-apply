import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from jobpilot_core.db.database import get_db
from jobpilot_core.services.application_service import ApplicationService
from jobpilot_core.models.models import ApplicationModel, ApplicationEventModel

router = APIRouter(prefix="/api/applications", tags=["Applications"])

class ApplicationCreateRequest(BaseModel):
    candidate_id: str
    job_id: str
    source: Optional[str] = "direct_ats"

class ApplicationResponseSchema(BaseModel):
    id: str
    job_id: str
    candidate_id: str
    source: str
    resume_version_id: str
    match_score: float
    validation_score: float
    application_method: str
    status: str
    submitted_at: Optional[str] = None
    submission_confidence: Optional[float] = None

class ApplicationEventSchema(BaseModel):
    id: str
    application_id: str
    event_type: str
    payload: dict
    created_at: str

@router.post("/create", response_model=ApplicationResponseSchema)
async def create_application(
    req: ApplicationCreateRequest,
    db: AsyncSession = Depends(get_db)
):
    app_model = await ApplicationService.create_application(
        db, candidate_id=req.candidate_id, job_id=req.job_id, source=req.source or "direct_ats"
    )
    return ApplicationResponseSchema(
        id=app_model.id,
        job_id=app_model.job_id,
        candidate_id=app_model.candidate_id,
        source=app_model.source,
        resume_version_id=app_model.resume_version_id,
        match_score=app_model.match_score,
        validation_score=app_model.validation_score,
        application_method=app_model.application_method,
        status=app_model.status,
        submitted_at=app_model.submitted_at.isoformat() if app_model.submitted_at else None,
        submission_confidence=app_model.submission_confidence
    )

@router.post("/{app_id}/advance", response_model=ApplicationResponseSchema)
async def advance_application(
    app_id: str,
    db: AsyncSession = Depends(get_db)
):
    try:
        app_model = await ApplicationService.advance_application_pipeline(db, app_id)
        return ApplicationResponseSchema(
            id=app_model.id,
            job_id=app_model.job_id,
            candidate_id=app_model.candidate_id,
            source=app_model.source,
            resume_version_id=app_model.resume_version_id,
            match_score=app_model.match_score,
            validation_score=app_model.validation_score,
            application_method=app_model.application_method,
            status=app_model.status,
            submitted_at=app_model.submitted_at.isoformat() if app_model.submitted_at else None,
            submission_confidence=app_model.submission_confidence
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{app_id}", response_model=ApplicationResponseSchema)
async def get_application(
    app_id: str,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ApplicationModel).where(ApplicationModel.id == app_id)
    res = await db.execute(stmt)
    app_model = res.scalar_one_or_none()
    if not app_model:
        raise HTTPException(status_code=404, detail="Application record not found")

    return ApplicationResponseSchema(
        id=app_model.id,
        job_id=app_model.job_id,
        candidate_id=app_model.candidate_id,
        source=app_model.source,
        resume_version_id=app_model.resume_version_id,
        match_score=app_model.match_score,
        validation_score=app_model.validation_score,
        application_method=app_model.application_method,
        status=app_model.status,
        submitted_at=app_model.submitted_at.isoformat() if app_model.submitted_at else None,
        submission_confidence=app_model.submission_confidence
    )

@router.get("/{app_id}/events", response_model=List[ApplicationEventSchema])
async def get_application_events(
    app_id: str,
    db: AsyncSession = Depends(get_db)
):
    events = await ApplicationService.get_application_events(db, app_id)
    return [
        ApplicationEventSchema(
            id=evt.id,
            application_id=evt.application_id,
            event_type=evt.event_type,
            payload=json.loads(evt.payload) if isinstance(evt.payload, str) else evt.payload,
            created_at=evt.created_at.isoformat()
        )
        for evt in events
    ]
