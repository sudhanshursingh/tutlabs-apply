from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel


from jobpilot_core.db.database import get_db
from jobpilot_core.services.candidate_service import CandidateService
from jobpilot_core.schemas.schemas import CandidateProfileSchema, CandidateFactSchema

router = APIRouter(prefix="/api/candidate", tags=["Candidate"])

class FactImportRequest(BaseModel):
    candidate_id: str
    raw_text: str
    source: Optional[str] = "resume_text"
    auto_verify: Optional[bool] = False

class FactVerifyRequest(BaseModel):
    verified: bool = True

@router.post("/profile", response_model=CandidateProfileSchema)
async def create_or_update_profile(
    profile_data: dict,
    db: AsyncSession = Depends(get_db)
):
    profile = await CandidateService.create_or_update_profile(db, profile_data)
    import json
    # Convert JSON strings back to lists for response model
    return CandidateProfileSchema(
        id=profile.id,
        user_id=profile.user_id,
        full_name=profile.full_name,
        email=profile.email,
        phone=profile.phone,
        current_location=profile.current_location,
        preferred_locations=json.loads(profile.preferred_locations) if isinstance(profile.preferred_locations, str) else profile.preferred_locations,
        total_experience_months=profile.total_experience_months,
        target_roles=json.loads(profile.target_roles) if isinstance(profile.target_roles, str) else profile.target_roles,
        target_min_salary=profile.target_min_salary,
        target_max_salary=profile.target_max_salary,
        preferred_company_types=json.loads(profile.preferred_company_types) if profile.preferred_company_types and isinstance(profile.preferred_company_types, str) else profile.preferred_company_types,
        work_authorization=profile.work_authorization
    )

@router.get("/profile/{candidate_id}", response_model=CandidateProfileSchema)
async def get_profile(
    candidate_id: str,
    db: AsyncSession = Depends(get_db)
):
    profile = await CandidateService.get_profile(db, candidate_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Candidate profile not found")
    import json
    return CandidateProfileSchema(
        id=profile.id,
        user_id=profile.user_id,
        full_name=profile.full_name,
        email=profile.email,
        phone=profile.phone,
        current_location=profile.current_location,
        preferred_locations=json.loads(profile.preferred_locations) if isinstance(profile.preferred_locations, str) else profile.preferred_locations,
        total_experience_months=profile.total_experience_months,
        target_roles=json.loads(profile.target_roles) if isinstance(profile.target_roles, str) else profile.target_roles,
        target_min_salary=profile.target_min_salary,
        target_max_salary=profile.target_max_salary,
        preferred_company_types=json.loads(profile.preferred_company_types) if profile.preferred_company_types and isinstance(profile.preferred_company_types, str) else profile.preferred_company_types,
        work_authorization=profile.work_authorization
    )

@router.post("/facts/import", response_model=List[CandidateFactSchema])
async def import_facts(
    req: FactImportRequest,
    db: AsyncSession = Depends(get_db)
):
    facts = await CandidateService.extract_facts_from_text(
        db,
        candidate_id=req.candidate_id,
        raw_text=req.raw_text,
        source=req.source or "resume_text",
        auto_verify=req.auto_verify or False
    )
    return facts

@router.get("/facts/{candidate_id}", response_model=List[CandidateFactSchema])
async def list_candidate_facts(
    candidate_id: str,
    verified_only: bool = Query(False, description="Filter for verified facts only"),
    category: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    if verified_only:
        facts = await CandidateService.get_verified_facts(db, candidate_id, category=category)
    else:
        facts = await CandidateService.get_all_facts(db, candidate_id)
    return facts

@router.patch("/facts/{fact_id}/verify", response_model=CandidateFactSchema)
async def verify_fact(
    fact_id: str,
    req: FactVerifyRequest,
    db: AsyncSession = Depends(get_db)
):
    fact = await CandidateService.mark_fact_verified(db, fact_id, verified=req.verified)
    if not fact:
        raise HTTPException(status_code=404, detail="Candidate fact not found")
    return fact

@router.post("/resume/upload")
async def upload_resume_file(
    file: UploadFile = File(...),
    candidate_id: str = Form("cand_default"),
    db: AsyncSession = Depends(get_db)
):
    """Uploads candidate resume file (PDF, DOCX, TXT), parses candidate facts & profile."""
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    result = await CandidateService.parse_and_import_resume_file(
        db, candidate_id=candidate_id, file_bytes=content, filename=file.filename or "resume.pdf"
    )

    import json
    prof = result["profile"]
    return {
        "status": "SUCCESS",
        "candidate_id": prof.id,
        "full_name": prof.full_name,
        "email": prof.email,
        "total_experience_months": prof.total_experience_months,
        "facts_count": len(result["facts"]),
        "facts": [
            {
                "id": f.id,
                "category": f.category,
                "value": f.value,
                "verified": f.verified,
                "source": f.source
            } for f in result["facts"]
        ]
    }

