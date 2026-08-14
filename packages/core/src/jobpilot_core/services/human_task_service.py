import json
import uuid
import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from jobpilot_core.models.models import HumanTaskModel, ApplicationModel, ApplicationEventModel
from jobpilot_core.services.application_service import ApplicationService
from jobpilot_applications.state_machine import ApplicationStateMachine, ApplicationState

class HumanTaskService:
    """Manages Human-in-the-Loop intervention tasks (LOGIN, CAPTCHA, OTP, SCREENING_QUESTION, SUBMIT)."""

    @staticmethod
    async def create_task(
        db: AsyncSession,
        application_id: str,
        task_type: str,
        instructions: str,
        target_url: str,
        priority: str = "HIGH",
        screenshot_path: Optional[str] = None
    ) -> HumanTaskModel:
        task_id = f"task_{uuid.uuid4().hex[:8]}"
        task = HumanTaskModel(
            id=task_id,
            application_id=application_id,
            task_type=task_type.upper(),
            instructions=instructions,
            screenshot_path=screenshot_path,
            target_url=target_url,
            priority=priority.upper(),
            status="PENDING",
            created_at=datetime.datetime.utcnow()
        )
        db.add(task)
        await db.commit()
        await db.refresh(task)

        await ApplicationService.log_event(db, application_id, "HUMAN_TASK_CREATED", {
            "task_id": task_id,
            "task_type": task_type,
            "priority": priority
        })

        return task

    @staticmethod
    async def get_pending_tasks(db: AsyncSession) -> List[HumanTaskModel]:
        stmt = select(HumanTaskModel).where(HumanTaskModel.status == "PENDING").order_by(HumanTaskModel.created_at.desc())
        res = await db.execute(stmt)
        return res.scalars().all()

    @staticmethod
    async def get_task(db: AsyncSession, task_id: str) -> Optional[HumanTaskModel]:
        stmt = select(HumanTaskModel).where(HumanTaskModel.id == task_id)
        res = await db.execute(stmt)
        return res.scalar_one_or_none()

    @classmethod
    async def resolve_task(
        cls,
        db: AsyncSession,
        task_id: str,
        resolution_data: Dict[str, Any]
    ) -> HumanTaskModel:
        task = await cls.get_task(db, task_id)
        if not task:
            raise ValueError(f"Task '{task_id}' not found")

        if task.status == "RESOLVED":
            return task

        task.status = "RESOLVED"
        task.resolved_at = datetime.datetime.utcnow()

        # Resume application pipeline state machine
        app_stmt = select(ApplicationModel).where(ApplicationModel.id == task.application_id)
        app_res = await db.execute(app_stmt)
        application = app_res.scalar_one_or_none()

        if application and application.status == ApplicationState.HUMAN_INTERVENTION_REQUIRED:
            ApplicationStateMachine.validate_transition(application.status, ApplicationState.SUBMITTED)
            application.status = ApplicationState.SUBMITTED
            application.submitted_at = datetime.datetime.utcnow()
            application.submission_confidence = 1.0

            await ApplicationService.log_event(db, application.id, "HUMAN_TASK_RESOLVED", {
                "task_id": task_id,
                "resolution_data": resolution_data
            })
            await ApplicationService.log_event(db, application.id, "SUBMISSION_COMPLETED", {
                "method": "HUMAN_ASSISTED_APPROVED"
            })

        await db.commit()
        await db.refresh(task)
        return task
