import json
import uuid
import datetime
from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from jobpilot_core.models.models import (
    ApplicationModel, ApplicationEventModel, JobModel, CandidateProfileModel, HumanTaskModel
)
from jobpilot_applications.state_machine import ApplicationStateMachine, ApplicationState
from jobpilot_core.services.validation_service import JobValidationEngine
from jobpilot_core.services.match_service import MatchService
from jobpilot_core.services.resume_service import ResumeService

class ApplicationService:
    """Orchestrates end-to-end job application lifecycle, state transitions, and audit event logging."""

    @staticmethod
    async def log_event(
        db: AsyncSession,
        application_id: str,
        event_type: str,
        payload: Dict[str, Any]
    ) -> ApplicationEventModel:
        event = ApplicationEventModel(
            id=f"evt_{uuid.uuid4().hex[:8]}",
            application_id=application_id,
            event_type=event_type,
            payload=json.dumps(payload),
            created_at=datetime.datetime.utcnow()
        )
        db.add(event)
        await db.commit()
        await db.refresh(event)
        return event

    @classmethod
    async def create_application(
        cls,
        db: AsyncSession,
        candidate_id: str,
        job_id: str,
        source: str = "direct_ats"
    ) -> ApplicationModel:
        app_id = f"app_{uuid.uuid4().hex[:8]}"
        application = ApplicationModel(
            id=app_id,
            job_id=job_id,
            candidate_id=candidate_id,
            source=source,
            resume_version_id="",
            match_score=0.0,
            validation_score=0.0,
            application_method="PERMITTED_AUTOMATION" if source == "direct_ats" else "HUMAN_ASSISTED",
            status=ApplicationState.DISCOVERED
        )
        db.add(application)
        await db.commit()
        await db.refresh(application)

        await cls.log_event(db, app_id, "APPLICATION_CREATED", {
            "job_id": job_id,
            "candidate_id": candidate_id,
            "source": source,
            "initial_status": ApplicationState.DISCOVERED
        })

        return application

    @classmethod
    async def advance_application_pipeline(
        cls,
        db: AsyncSession,
        application_id: str
    ) -> ApplicationModel:
        stmt = select(ApplicationModel).where(ApplicationModel.id == application_id)
        res = await db.execute(stmt)
        app = res.scalar_one_or_none()

        if not app:
            raise ValueError(f"Application '{application_id}' not found")

        # Step 1: DISCOVERED -> VALIDATED
        if app.status == ApplicationState.DISCOVERED:
            val = await JobValidationEngine.validate_job(db, app.job_id)
            if val.scam_risk_score >= 60:
                ApplicationStateMachine.validate_transition(app.status, ApplicationState.SCAM_BLOCKED)
                app.status = ApplicationState.SCAM_BLOCKED
                await cls.log_event(db, app.id, "SCAM_BLOCKED", {"risk_score": val.scam_risk_score})
                await db.commit()
                return app
            elif val.is_expired:
                ApplicationStateMachine.validate_transition(app.status, ApplicationState.EXPIRED)
                app.status = ApplicationState.EXPIRED
                await cls.log_event(db, app.id, "EXPIRED", {"freshness_score": val.freshness_score})
                await db.commit()
                return app
            else:
                ApplicationStateMachine.validate_transition(app.status, ApplicationState.VALIDATED)
                app.status = ApplicationState.VALIDATED
                app.validation_score = float(val.freshness_score)
                await cls.log_event(db, app.id, "JOB_VALIDATED", {
                    "freshness_score": val.freshness_score,
                    "company_verified": val.company_verified
                })
                await db.commit()

        # Step 2: VALIDATED -> QUALIFIED
        if app.status == ApplicationState.VALIDATED:
            match_res = await MatchService.match_candidate_and_job(db, app.job_id, app.candidate_id)
            if match_res.decision in ["PRIORITY", "HIGH", "MEDIUM"]:
                ApplicationStateMachine.validate_transition(app.status, ApplicationState.QUALIFIED)
                app.status = ApplicationState.QUALIFIED
                app.match_score = match_res.overall_match_score
                await cls.log_event(db, app.id, "MATCH_SCORED", {
                    "match_score": match_res.overall_match_score,
                    "decision": match_res.decision
                })
                await db.commit()
            else:
                ApplicationStateMachine.validate_transition(app.status, ApplicationState.REJECTED)
                app.status = ApplicationState.REJECTED
                await cls.log_event(db, app.id, "MATCH_REJECTED", {
                    "match_score": match_res.overall_match_score,
                    "reason": match_res.hard_rejection_reason
                })
                await db.commit()
                return app

        # Step 3: QUALIFIED -> TAILORED
        if app.status == ApplicationState.QUALIFIED:
            resume_ver, _ = await ResumeService.generate_tailored_resume(db, app.candidate_id, app.job_id)
            ApplicationStateMachine.validate_transition(app.status, ApplicationState.TAILORED)
            app.status = ApplicationState.TAILORED
            app.resume_version_id = resume_ver.id
            await cls.log_event(db, app.id, "RESUME_GENERATED", {
                "resume_version_id": resume_ver.id,
                "variant_used": resume_ver.variant_used,
                "pdf_path": resume_ver.pdf_path
            })
            await db.commit()

        # Step 4: TAILORED -> READY_FOR_SUBMISSION
        if app.status == ApplicationState.TAILORED:
            ApplicationStateMachine.validate_transition(app.status, ApplicationState.READY_FOR_SUBMISSION)
            app.status = ApplicationState.READY_FOR_SUBMISSION
            await cls.log_event(db, app.id, "READY_FOR_SUBMISSION", {})
            await db.commit()

        # Step 5: READY_FOR_SUBMISSION -> SUBMITTED or HUMAN_INTERVENTION_REQUIRED
        if app.status == ApplicationState.READY_FOR_SUBMISSION:
            if app.source in ["naukri", "linkedin"]:
                ApplicationStateMachine.validate_transition(app.status, ApplicationState.HUMAN_INTERVENTION_REQUIRED)
                app.status = ApplicationState.HUMAN_INTERVENTION_REQUIRED

                # Create Human Task Record
                task = HumanTaskModel(
                    id=f"task_{uuid.uuid4().hex[:8]}",
                    application_id=app.id,
                    task_type="SUBMIT",
                    instructions=f"Platform terms prohibit automated submission for {app.source}. Please review tailored resume and submit manually.",
                    target_url=f"https://{app.source}.com/apply",
                    priority="HIGH",
                    status="PENDING"
                )
                db.add(task)
                await cls.log_event(db, app.id, "HUMAN_TASK_CREATED", {"task_type": "SUBMIT", "source": app.source})
                await db.commit()
            else:
                ApplicationStateMachine.validate_transition(app.status, ApplicationState.SUBMITTED)
                app.status = ApplicationState.SUBMITTED
                app.submitted_at = datetime.datetime.utcnow()
                app.submission_confidence = 0.98
                await cls.log_event(db, app.id, "SUBMISSION_COMPLETED", {"method": "PERMITTED_AUTOMATION"})
                await db.commit()

        await db.refresh(app)
        return app

    @classmethod
    async def get_application_events(cls, db: AsyncSession, application_id: str) -> List[ApplicationEventModel]:
        stmt = select(ApplicationEventModel).where(ApplicationEventModel.application_id == application_id).order_by(ApplicationEventModel.created_at.asc())
        res = await db.execute(stmt)
        return res.scalars().all()
