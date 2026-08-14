from typing import Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from jobpilot_core.db.database import get_db
from jobpilot_worker.worker import worker_instance

router = APIRouter(prefix="/api/worker", tags=["Background Worker"])

@router.get("/status")
async def get_worker_status():
    return {
        "status": "RUNNING" if worker_instance.is_running else "IDLE",
        "last_run_at": worker_instance.last_run_at.isoformat() if worker_instance.last_run_at else None,
        "total_cycles_executed": worker_instance.total_cycles_executed
    }

@router.post("/trigger")
async def trigger_worker_cycle(
    db: AsyncSession = Depends(get_db)
):
    result = await worker_instance.run_single_worker_cycle(db)
    return result

from pydantic import BaseModel
from typing import Optional, List

class ScanAndApplyRequest(BaseModel):
    candidate_id: Optional[str] = "cand_default"
    platform_names: Optional[List[str]] = None
    min_match_score: Optional[float] = 75.0

@router.post("/scan-and-apply")
async def trigger_scan_and_apply(
    req: ScanAndApplyRequest,
    db: AsyncSession = Depends(get_db)
):
    """Triggers end-to-end resume-driven scanner, matcher, and auto-applier."""
    from jobpilot_core.services.orchestrator_service import ScanAndApplyOrchestrator
    summary = await ScanAndApplyOrchestrator.run_scan_and_apply(
        db,
        candidate_id=req.candidate_id or "cand_default",
        platform_names=req.platform_names,
        min_match_score=req.min_match_score or 75.0
    )
    return summary

