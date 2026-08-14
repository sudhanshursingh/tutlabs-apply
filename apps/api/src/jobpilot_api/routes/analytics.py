from typing import List, Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from jobpilot_core.db.database import get_db
from jobpilot_core.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/api/analytics", tags=["Analytics & Observability"])

@router.get("/metrics")
async def get_analytics_metrics(
    db: AsyncSession = Depends(get_db)
):
    metrics = await AnalyticsService.get_system_metrics(db)
    return metrics

@router.get("/audit_logs")
async def get_scrubbed_audit_logs(
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    logs = await AnalyticsService.get_scrubbed_audit_logs(db, limit=limit)
    return logs
