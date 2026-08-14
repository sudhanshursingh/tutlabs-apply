import pytest
from httpx import AsyncClient, ASGITransport
from jobpilot_api.main import app
from jobpilot_core.db.database import reset_db

@pytest.mark.asyncio
async def test_applications_api_flow():
    await reset_db()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Create candidate & facts
        await client.post("/api/candidate/profile", json={
            "id": "cand_api_app",
            "full_name": "API Candidate",
            "email": "api_cand@example.com",
            "phone": "+919876543210",
            "current_location": "Mumbai",
            "total_experience_months": 24,
            "target_roles": ["Java Developer"],
            "target_min_salary": 1200000
        })
        await client.post("/api/candidate/facts/import", json={
            "candidate_id": "cand_api_app",
            "raw_text": "Java 17, Spring Boot, SQL",
            "auto_verify": True
        })

        # 2. Ingest job
        res_job = await client.post("/api/jobs/ingest", json={
            "source": "direct_ats",
            "raw_payload": {
                "id": "job_api_app_001",
                "title": "Java Developer",
                "company": "APIAppCorp",
                "domain": "apiappcorp.com",
                "location": "Mumbai",
                "description": "Looking for Java Spring Boot developer."
            }
        })
        job_id = res_job.json()["id"]

        # 3. Create application via API
        res_create = await client.post("/api/applications/create", json={
            "candidate_id": "cand_api_app",
            "job_id": job_id,
            "source": "direct_ats"
        })
        assert res_create.status_code == 200
        app_data = res_create.json()
        app_id = app_data["id"]
        assert app_data["status"] == "DISCOVERED"

        # 4. Advance application via API
        res_adv = await client.post(f"/api/applications/{app_id}/advance")
        assert res_adv.status_code == 200
        adv_data = res_adv.json()
        assert adv_data["status"] == "SUBMITTED"

        # 5. Fetch audit trail events via API
        res_events = await client.get(f"/api/applications/{app_id}/events")
        assert res_events.status_code == 200
        events = res_events.json()
        assert len(events) >= 5
