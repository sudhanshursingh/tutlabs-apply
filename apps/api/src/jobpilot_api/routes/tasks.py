from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from jobpilot_core.db.database import get_db
from jobpilot_core.services.human_task_service import HumanTaskService

router = APIRouter(prefix="/api/tasks", tags=["Human Tasks"])

class TaskCreateRequest(BaseModel):
    application_id: str
    task_type: str
    instructions: str
    target_url: str
    priority: Optional[str] = "HIGH"
    screenshot_path: Optional[str] = None

class TaskResolveRequest(BaseModel):
    resolution_data: Dict[str, Any]

class HumanTaskResponseSchema(BaseModel):
    id: str
    application_id: str
    task_type: str
    instructions: str
    screenshot_path: Optional[str] = None
    target_url: str
    priority: str
    status: str
    created_at: str
    resolved_at: Optional[str] = None

@router.post("/create", response_model=HumanTaskResponseSchema)
async def create_human_task(
    req: TaskCreateRequest,
    db: AsyncSession = Depends(get_db)
):
    task = await HumanTaskService.create_task(
        db,
        application_id=req.application_id,
        task_type=req.task_type,
        instructions=req.instructions,
        target_url=req.target_url,
        priority=req.priority or "HIGH",
        screenshot_path=req.screenshot_path
    )
    return HumanTaskResponseSchema(
        id=task.id,
        application_id=task.application_id,
        task_type=task.task_type,
        instructions=task.instructions,
        screenshot_path=task.screenshot_path,
        target_url=task.target_url,
        priority=task.priority,
        status=task.status,
        created_at=task.created_at.isoformat(),
        resolved_at=task.resolved_at.isoformat() if task.resolved_at else None
    )

@router.get("/pending", response_model=List[HumanTaskResponseSchema])
async def get_pending_human_tasks(
    db: AsyncSession = Depends(get_db)
):
    tasks = await HumanTaskService.get_pending_tasks(db)
    return [
        HumanTaskResponseSchema(
            id=t.id,
            application_id=t.application_id,
            task_type=t.task_type,
            instructions=t.instructions,
            screenshot_path=t.screenshot_path,
            target_url=t.target_url,
            priority=t.priority,
            status=t.status,
            created_at=t.created_at.isoformat(),
            resolved_at=t.resolved_at.isoformat() if t.resolved_at else None
        )
        for t in tasks
    ]

@router.get("/{task_id}", response_model=HumanTaskResponseSchema)
async def get_task(
    task_id: str,
    db: AsyncSession = Depends(get_db)
):
    task = await HumanTaskService.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return HumanTaskResponseSchema(
        id=task.id,
        application_id=task.application_id,
        task_type=task.task_type,
        instructions=task.instructions,
        screenshot_path=task.screenshot_path,
        target_url=task.target_url,
        priority=task.priority,
        status=task.status,
        created_at=task.created_at.isoformat(),
        resolved_at=task.resolved_at.isoformat() if task.resolved_at else None
    )

@router.post("/{task_id}/resolve", response_model=HumanTaskResponseSchema)
async def resolve_task(
    task_id: str,
    req: TaskResolveRequest,
    db: AsyncSession = Depends(get_db)
):
    try:
        task = await HumanTaskService.resolve_task(db, task_id, req.resolution_data)
        return HumanTaskResponseSchema(
            id=task.id,
            application_id=task.application_id,
            task_type=task.task_type,
            instructions=task.instructions,
            screenshot_path=task.screenshot_path,
            target_url=task.target_url,
            priority=task.priority,
            status=task.status,
            created_at=task.created_at.isoformat(),
            resolved_at=task.resolved_at.isoformat() if task.resolved_at else None
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
