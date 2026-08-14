import uuid
import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from jobpilot_core.models.models import (
    CandidateProfileModel, JobModel, ApplicationModel, PlatformCredentialModel
)
from jobpilot_core.services.candidate_service import CandidateService
from jobpilot_core.services.job_service import JobService
from jobpilot_core.services.validation_service import JobValidationEngine
from jobpilot_core.services.match_service import MatchService

from jobpilot_core.services.resume_service import ResumeService
from jobpilot_core.services.application_service import ApplicationService
from jobpilot_core.services.human_task_service import HumanTaskService

from jobpilot_sources.direct_ats import DirectATSAdapter
from jobpilot_sources.naukri import NaukriAdapter
from jobpilot_sources.linkedin import LinkedInAdapter
from jobpilot_sources.policy_engine import SourcePolicyEngine


class ScanAndApplyOrchestrator:
    """
    Core end-to-end engine:
    Scans openings across candidate's active connected job platforms,
    validates & matches listings against uploaded resume/verified facts,
    and automatically applies or queues human tasks.
    """

    @staticmethod
    async def run_scan_and_apply(
        db: AsyncSession,
        candidate_id: str,
        platform_names: Optional[List[str]] = None,
        min_match_score: float = 75.0
    ) -> Dict[str, Any]:

        # 1. Fetch Candidate Profile & Verified Facts
        profile = await CandidateService.get_profile(db, candidate_id)
        if not profile:
            # Create a default profile if none exists
            profile = await CandidateService.create_or_update_profile(db, {
                "id": candidate_id,
                "full_name": "Applicant",
                "email": "applicant@example.com",
                "phone": "+1-555-0199",
                "current_location": "Remote / Hybrid",
                "preferred_locations": ["Remote", "Bangalore", "Mumbai"],
                "total_experience_months": 36,
                "target_roles": ["Software Engineer", "Backend Engineer"],
                "target_min_salary": 1000000,
                "work_authorization": "Eligible"
            })

        verified_facts = await CandidateService.get_verified_facts(db, candidate_id)

        # 2. Determine Active Platforms
        if not platform_names:
            stmt = select(PlatformCredentialModel).where(
                PlatformCredentialModel.user_id == profile.user_id,
                PlatformCredentialModel.is_active == True
            )
            res = await db.execute(stmt)
            active_creds = res.scalars().all()
            platform_names = [c.platform_name for c in active_creds] if active_creds else ["direct_ats", "naukri", "linkedin"]

        # 3. Discover & Ingest Jobs from Sources
        raw_discovered_jobs = []

        if "direct_ats" in platform_names:
            ats_adapter = DirectATSAdapter()
            raw_discovered_jobs.extend(ats_adapter.discover({"keywords": "Engineer"}))

        if "naukri" in platform_names:
            naukri_adapter = NaukriAdapter()
            raw_discovered_jobs.extend(naukri_adapter.discover({"keywords": "Backend Engineer"}))

        if "linkedin" in platform_names:
            linkedin_adapter = LinkedInAdapter()
            raw_discovered_jobs.extend(linkedin_adapter.discover({"keywords": "Software Engineer"}))

        processed_jobs = []
        applied_applications = []
        queued_human_tasks = []
        rejected_jobs = []

        # 4. Process Each Discovered Job
        for raw_job in raw_discovered_jobs:
            # 4a. Ingest Job into DB
            job = await JobService.ingest_raw_job(db, raw_payload=raw_job["raw_payload"], source=raw_job["source"])


            # 4b. Validate Job (Freshness + Fraud Check)
            val_model = await JobValidationEngine.validate_job(db, job.id)

            if val_model.scam_risk_score >= 50 or val_model.is_expired or val_model.is_duplicate:
                rejected_jobs.append({
                    "job_id": job.id,
                    "title": job.title,
                    "company": job.company_name,
                    "reason": f"Validation Failed: Scam risk {val_model.scam_risk_score}%, Expired: {val_model.is_expired}"
                })
                continue

            # 4c. Calculate Compatibility Match Score
            match_model = await MatchService.match_candidate_and_job(db, job.id, candidate_id)

            if match_model.overall_match_score < min_match_score or match_model.decision == "REJECT":
                rejected_jobs.append({
                    "job_id": job.id,
                    "title": job.title,
                    "company": job.company_name,
                    "reason": f"Match score {match_model.overall_match_score:.1f}% below threshold {min_match_score}% ({match_model.decision})"
                })
                continue

            # 4d. Create and Advance Application Pipeline
            app_model = await ApplicationService.create_application(
                db, candidate_id=candidate_id, job_id=job.id, source=job.source
            )
            updated_app = await ApplicationService.advance_application_pipeline(db, app_model.id)

            if updated_app.status == "SUBMITTED":
                applied_applications.append({
                    "application_id": updated_app.id,
                    "job_title": job.title,
                    "company": job.company_name,
                    "source": job.source,
                    "match_score": match_model.overall_match_score,
                    "status": "SUBMITTED",
                    "mode": "PERMITTED_AUTOMATION"
                })
            else:
                queued_human_tasks.append({
                    "application_id": updated_app.id,
                    "job_title": job.title,
                    "company": job.company_name,
                    "source": job.source,
                    "match_score": match_model.overall_match_score,
                    "status": updated_app.status,
                    "target_url": job.source_url
                })

            processed_jobs.append({
                "job_id": job.id,
                "title": job.title,
                "company": job.company_name,
                "match_score": match_model.overall_match_score,
                "source": job.source
            })


        return {
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "candidate_id": candidate_id,
            "platforms_scanned": platform_names,
            "jobs_discovered": len(raw_discovered_jobs),
            "jobs_qualified": len(processed_jobs),
            "applications_submitted_auto": len(applied_applications),
            "human_tasks_queued": len(queued_human_tasks),
            "jobs_rejected": len(rejected_jobs),
            "applied_applications": applied_applications,
            "queued_human_tasks": queued_human_tasks,
            "rejected_jobs": rejected_jobs
        }
