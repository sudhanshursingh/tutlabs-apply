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
