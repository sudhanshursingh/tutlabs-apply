import pytest
from httpx import AsyncClient, ASGITransport
from jobpilot_api.main import app
from jobpilot_core.db.database import reset_db

@pytest.mark.asyncio
async def test_matching_api_flow():
    await reset_db()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Create candidate profile via API
        profile_payload = {
            "id": "cand_match_api",
            "full_name": "Matching Dev",
            "email": "match@example.com",
            "phone": "+919876543210",
            "current_location": "Mumbai",
            "preferred_locations": ["Mumbai", "Remote"],
            "total_experience_months": 24,
            "target_roles": ["Java Developer"],
            "target_min_salary": 1200000,
            "work_authorization": "India Resident"
        }
        await client.post("/api/candidate/profile", json=profile_payload)

        # 2. Add and verify candidate skill fact via API
        import_payload = {
            "candidate_id": "cand_match_api",
            "raw_text": "Java 17, Spring Boot, SQL",
            "auto_verify": True
        }
        res_import = await client.post("/api/candidate/facts/import", json=import_payload)
        assert res_import.status_code == 200

        # 3. Ingest qualified job listing via API
        job_payload = {
            "source": "direct_ats",
            "raw_payload": {
                "id": "job_match_001",
                "title": "Java Developer",
                "company": "MatchCorp",
                "location": "Mumbai",
                "salary_min": 1400000,
                "salary_max": 1800000,
                "experience_min": 2,
                "description": "Looking for Java Spring Boot developer."
            }
        }
        res_job = await client.post("/api/jobs/ingest", json=job_payload)
        job_id = res_job.json()["id"]

        # 4. Trigger candidate-job match via API
        res_match = await client.post(f"/api/jobs/{job_id}/match/cand_match_api")
        assert res_match.status_code == 200
        match_data = res_match.json()

        assert match_data["job_id"] == job_id
        assert match_data["candidate_id"] == "cand_match_api"
        assert match_data["overall_match_score"] >= 80.0
        assert match_data["decision"] in ["PRIORITY", "HIGH"]

        # 5. Fetch match record via GET API
        res_get_match = await client.get(f"/api/jobs/{job_id}/match")
        assert res_get_match.status_code == 200
        assert res_get_match.json()["id"] == match_data["id"]
