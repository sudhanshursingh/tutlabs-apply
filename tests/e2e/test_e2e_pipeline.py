import pytest
from httpx import AsyncClient, ASGITransport
from jobpilot_api.main import app
from jobpilot_core.db.database import reset_db

@pytest.mark.asyncio
async def test_e2e_jobpilot_pipeline():
    """Complete End-to-End System Pipeline Integration Test."""
    await reset_db()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Candidate Profile & Verified Facts Setup
        res_profile = await client.post("/api/candidate/profile", json={
            "id": "cand_e2e",
            "full_name": "E2E Candidate",
            "email": "e2e@example.com",
            "phone": "+919876543210",
            "current_location": "Mumbai",
            "preferred_locations": ["Mumbai", "Remote"],
            "total_experience_months": 24,
            "target_roles": ["Java Developer"],
            "target_min_salary": 1200000
        })
        assert res_profile.status_code == 200

        res_facts = await client.post("/api/candidate/facts/import", json={
            "candidate_id": "cand_e2e",
            "raw_text": "Java 17, Spring Boot, SQL, PostgreSQL",
            "auto_verify": True
        })
        assert res_facts.status_code == 200

        # 2. Ingest Qualified Direct ATS Job
        res_job = await client.post("/api/jobs/ingest", json={
            "source": "direct_ats",
            "raw_payload": {
                "id": "job_e2e_001",
                "title": "Senior Java Developer",
                "company": "E2ETech",
                "domain": "e2etech.com",
                "location": "Mumbai",
                "experience_min": 2,
                "salary_min": 1400000,
                "salary_max": 1800000,
                "description": "Looking for Java Spring Boot backend engineer."
            }
        })
        assert res_job.status_code == 200
        job_id = res_job.json()["id"]

        # 3. Create Application & Advance Pipeline
        res_app_create = await client.post("/api/applications/create", json={
            "candidate_id": "cand_e2e",
            "job_id": job_id,
            "source": "direct_ats"
        })
        assert res_app_create.status_code == 200
        app_id = res_app_create.json()["id"]

        res_advance = await client.post(f"/api/applications/{app_id}/advance")
        assert res_advance.status_code == 200
        app_data = res_advance.json()
        assert app_data["status"] == "SUBMITTED"
        assert app_data["match_score"] >= 80.0

        # 4. Fetch Generated Resume Metadata & Download PDF
        resume_id = app_data["resume_version_id"]
        res_dl = await client.get(f"/api/resume/{resume_id}/download")
        assert res_dl.status_code == 200
        assert res_dl.headers["content-type"] == "application/pdf"

        # 5. Query Real-Time Analytics & Scrubbed Audit Logs
        res_metrics = await client.get("/api/analytics/metrics")
        assert res_metrics.status_code == 200
        metrics = res_metrics.json()
        assert metrics["total_jobs_ingested"] >= 1
        assert metrics["submitted_applications"] >= 1

        res_logs = await client.get("/api/analytics/audit_logs")
        assert res_logs.status_code == 200
        assert len(res_logs.json()) >= 4
