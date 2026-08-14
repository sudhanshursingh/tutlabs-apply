from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from jobpilot_sources.policy_engine import SourcePolicyEngine
from jobpilot_sources.direct_ats import DirectATSAdapter
from jobpilot_sources.naukri import NaukriAdapter
from jobpilot_sources.linkedin import LinkedInAdapter

router = APIRouter(prefix="/api/sources", tags=["Source Policies & Adapters"])

class ApplyRequestSchema(BaseModel):
    candidate_id: str
    job_id: str
    resume_pdf_path: Optional[str] = None

class SourcePolicyResponseSchema(BaseModel):
    source_name: str
    execution_mode: str
    allowed_automation: str
    human_approval_required: bool
    tos_compliance_note: str

@router.get("/policies", response_model=List[SourcePolicyResponseSchema])
async def get_source_policies():
    policies = []
    for key, policy in SourcePolicyEngine.POLICIES.items():
        policies.append(SourcePolicyResponseSchema(
            source_name=policy["source_name"],
            execution_mode=policy["execution_mode"],
            allowed_automation=policy["allowed_automation"],
            human_approval_required=policy["human_approval_required"],
            tos_compliance_note=policy["tos_compliance_note"]
        ))
    return policies

@router.post("/{source_name}/apply")
async def execute_source_adapter(source_name: str, req: ApplyRequestSchema):
    source_clean = source_name.lower().strip()
    app_data = {
        "job_id": req.job_id,
        "candidate_id": req.candidate_id,
        "resume_pdf_path": req.resume_pdf_path or ""
    }

    if source_clean in ["direct_ats", "permitted_feed"]:
        adapter = DirectATSAdapter()
    elif source_clean == "naukri":
        adapter = NaukriAdapter()
    elif source_clean == "linkedin":
        adapter = LinkedInAdapter()
    else:
        # Default fallback to human-assisted adapter
        adapter = NaukriAdapter()

    result = adapter.apply(app_data)
    return result

# Credential Schemas & Routes
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from jobpilot_core.db.database import get_db
from jobpilot_core.models.models import PlatformCredentialModel
import uuid, json, datetime

class PlatformCredentialCreateSchema(BaseModel):
    user_id: Optional[str] = "usr_default"
    platform_name: str # naukri, linkedin, direct_ats
    username_or_email: Optional[str] = None
    auth_token_or_cookie: Optional[str] = None
    additional_notes: Optional[str] = None

@router.get("/credentials")
async def list_credentials(
    user_id: str = "usr_default",
    db: AsyncSession = Depends(get_db)
):
    stmt = select(PlatformCredentialModel).where(PlatformCredentialModel.user_id == user_id)
    res = await db.execute(stmt)
    records = res.scalars().all()
    out = []
    for r in records:
        creds = json.loads(r.credentials_json) if r.credentials_json else {}
        out.append({
            "id": r.id,
            "user_id": r.user_id,
            "platform_name": r.platform_name,
            "username_or_email": creds.get("username_or_email", "****"),
            "is_active": r.is_active,
            "last_connected_at": r.last_connected_at.isoformat() if r.last_connected_at else None
        })
    return out

@router.post("/credentials")
async def save_credential(
    req: PlatformCredentialCreateSchema,
    db: AsyncSession = Depends(get_db)
):
    user_id = req.user_id or "usr_default"
    stmt = select(PlatformCredentialModel).where(
        PlatformCredentialModel.user_id == user_id,
        PlatformCredentialModel.platform_name == req.platform_name.lower()
    )
    res = await db.execute(stmt)
    existing = res.scalar_one_or_none()

    creds_payload = json.dumps({
        "username_or_email": req.username_or_email or "",
        "auth_token_or_cookie": req.auth_token_or_cookie or "",
        "additional_notes": req.additional_notes or ""
    })

    if existing:
        existing.credentials_json = creds_payload
        existing.is_active = True
        existing.last_connected_at = datetime.datetime.utcnow()
        model = existing
    else:
        model = PlatformCredentialModel(
            id=f"cred_{uuid.uuid4().hex[:8]}",
            user_id=user_id,
            platform_name=req.platform_name.lower(),
            credentials_json=creds_payload,
            is_active=True,
            last_connected_at=datetime.datetime.utcnow()
        )
        db.add(model)

    await db.commit()
    await db.refresh(model)

    return {
        "status": "CONNECTED",
        "id": model.id,
        "platform_name": model.platform_name,
        "is_active": model.is_active,
        "last_connected_at": model.last_connected_at.isoformat()
    }

@router.delete("/credentials/{credential_id}")
async def delete_credential(
    credential_id: str,
    db: AsyncSession = Depends(get_db)
):
    stmt = delete(PlatformCredentialModel).where(PlatformCredentialModel.id == credential_id)
    await db.execute(stmt)
    await db.commit()
    return {"status": "DELETED", "id": credential_id}

