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
