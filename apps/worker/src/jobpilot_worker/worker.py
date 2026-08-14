import asyncio
import logging
import datetime
from typing import Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from jobpilot_core.db.database import get_db
from jobpilot_core.models.models import JobModel, ApplicationModel, CandidateProfileModel
from jobpilot_core.services.job_service import JobService
from jobpilot_core.services.application_service import ApplicationService
from jobpilot_applications.state_machine import ApplicationState

logger = logging.getLogger("jobpilot_worker")

class BackgroundWorker:
    """Async Background Worker Engine for job ingestion and application pipeline processing."""

    def __init__(self):
        self.is_running = False
        self.last_run_at = None
        self.total_cycles_executed = 0

    async def run_ingestion_cycle(self, db: AsyncSession) -> int:
        """Polls raw job feeds and ingests new listings."""
        sample_raw_jobs = [
            {
                "id": f"worker_job_{datetime.datetime.utcnow().strftime('%H%M%S')}_1",
                "title": "Senior Java Backend Engineer",
                "company": "WorkerTech Inc",
                "domain": "workertech.com",
                "location": "Mumbai",
                "experience_min": 2,
                "salary_min": 1400000,
                "description": "Looking for Java Spring Boot microservices developer.",
                "required_skills": ["Java", "Spring Boot", "SQL"]
            }
        ]

        ingested_count = 0
        for raw_job in sample_raw_jobs:
            job = await JobService.ingest_raw_job(db, raw_job, source="direct_ats")
            if job:
                ingested_count += 1
        return ingested_count

    async def run_pipeline_cycle(self, db: AsyncSession) -> int:
        """Scans pending applications and advances them through the state machine."""
        stmt = select(ApplicationModel).where(
            ApplicationModel.status.in_([
                ApplicationState.DISCOVERED,
                ApplicationState.VALIDATED,
                ApplicationState.QUALIFIED,
                ApplicationState.TAILORED
            ])
        )
        res = await db.execute(stmt)
        pending_apps = res.scalars().all()

        advanced_count = 0
        for app in pending_apps:
            try:
                await ApplicationService.advance_application_pipeline(db, app.id)
                advanced_count += 1
            except Exception as e:
                logger.error(f"Worker failed to advance application '{app.id}': {e}")
        return advanced_count

    async def run_single_worker_cycle(self, db: AsyncSession) -> Dict[str, Any]:
        """Executes a single synchronous worker processing iteration."""
        self.last_run_at = datetime.datetime.utcnow()
        self.total_cycles_executed += 1

        jobs_ingested = await self.run_ingestion_cycle(db)
        apps_advanced = await self.run_pipeline_cycle(db)

        return {
            "status": "SUCCESS",
            "cycle_number": self.total_cycles_executed,
            "executed_at": self.last_run_at.isoformat(),
            "jobs_ingested": jobs_ingested,
            "applications_advanced": apps_advanced
        }

worker_instance = BackgroundWorker()
