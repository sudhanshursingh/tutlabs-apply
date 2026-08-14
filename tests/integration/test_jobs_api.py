import pytest
from httpx import AsyncClient, ASGITransport
from jobpilot_api.main import app
from jobpilot_core.db.database import reset_db

@pytest.mark.asyncio
async def test_jobs_api_ingest_and_deduplicate():
    await reset_db()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Ingest original job listing
        payload1 = {
            "source": "direct_ats",
            "raw_payload": {
                "id": "ats_job_001",
                "title": "Backend Java Engineer",
                "company": "Payment Gateway Corp",
                "location": "Mumbai",
                "description": "Looking for Java Spring Boot engineer with SQL experience."
            }
        }
        res1 = await client.post("/api/jobs/ingest", json=payload1)
        assert res1.status_code == 200
        job1 = res1.json()
        assert job1["title"] == "Backend Java Engineer"
        assert job1["status"] == "NORMALIZED"

        # 2. Ingest duplicate job listing from a different portal
        payload2 = {
            "source": "naukri",
            "raw_payload": {
                "id": "naukri_job_002",
                "title": "Backend Java Engineer",
                "company": "Payment Gateway Corp Pvt Ltd",
                "location": "Mumbai",
                "description": "Looking for Java Spring Boot engineer with SQL experience."
            }
        }
        res2 = await client.post("/api/jobs/ingest", json=payload2)
        assert res2.status_code == 200
        job2 = res2.json()
        assert job2["status"] == "DUPLICATE"

        # 3. List jobs without duplicates (should return 1 job)
        res_list = await client.get("/api/jobs")
        assert res_list.status_code == 200
        jobs = res_list.json()
        assert len(jobs) == 1
        assert jobs[0]["id"] == job1["id"]

        # 4. List jobs with duplicates (should return 2 jobs)
        res_list_dup = await client.get("/api/jobs?include_duplicates=true")
        assert res_list_dup.status_code == 200
        all_jobs = res_list_dup.json()
        assert len(all_jobs) == 2
