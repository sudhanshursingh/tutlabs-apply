import pytest
from httpx import AsyncClient, ASGITransport
from jobpilot_api.main import app
from jobpilot_core.db.database import reset_db

@pytest.mark.asyncio
async def test_tasks_api_flow():
    await reset_db()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Create candidate, job, and application on Naukri
        await client.post("/api/candidate/profile", json={
            "id": "cand_api_task",
            "full_name": "Task Candidate",
            "email": "task_cand@example.com",
            "phone": "+919876543210",
            "current_location": "Mumbai",
            "total_experience_months": 24,
            "target_roles": ["Java Developer"],
            "target_min_salary": 1200000
        })
        await client.post("/api/candidate/facts/import", json={
            "candidate_id": "cand_api_task",
            "raw_text": "Java 17, Spring Boot, SQL",
            "auto_verify": True
        })
        res_job = await client.post("/api/jobs/ingest", json={
            "source": "naukri",
            "raw_payload": {
                "id": "job_naukri_api_task",
                "title": "Java Developer",
                "company": "NaukriAPICorp",
                "domain": "naukriapi.com",
                "location": "Mumbai",
                "description": "Looking for Java Spring Boot developer."
            }
        })
        job_id = res_job.json()["id"]

        res_app = await client.post("/api/applications/create", json={
            "candidate_id": "cand_api_task",
            "job_id": job_id,
            "source": "naukri"
        })
        app_id = res_app.json()["id"]

        # Advance application pipeline -> Pauses at HUMAN_INTERVENTION_REQUIRED
        await client.post(f"/api/applications/{app_id}/advance")

        # 2. Get Pending Tasks via API
        res_pending = await client.get("/api/tasks/pending")
        assert res_pending.status_code == 200
        pending_list = res_pending.json()
        assert len(pending_list) >= 1
        task_id = pending_list[0]["id"]

        # 3. Get Task details via API
        res_get_task = await client.get(f"/api/tasks/{task_id}")
        assert res_get_task.status_code == 200
        assert res_get_task.json()["id"] == task_id
        assert res_get_task.json()["status"] == "PENDING"

        # 4. Resolve Task via API
        res_resolve = await client.post(f"/api/tasks/{task_id}/resolve", json={
            "resolution_data": {"action": "APPROVED", "notes": "Approved by candidate via portal"}
        })
        assert res_resolve.status_code == 200
        assert res_resolve.json()["status"] == "RESOLVED"

        # 5. Verify application status was updated to SUBMITTED
        res_app_check = await client.get(f"/api/applications/{app_id}")
        assert res_app_check.status_code == 200
        assert res_app_check.json()["status"] == "SUBMITTED"
