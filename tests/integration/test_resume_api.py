import pytest
from httpx import AsyncClient, ASGITransport
from jobpilot_api.main import app
from jobpilot_core.db.database import reset_db

@pytest.mark.asyncio
async def test_resume_api_flow():
    await reset_db()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Create candidate profile
        profile_payload = {
            "id": "cand_resume_api",
            "full_name": "Resume Dev",
            "email": "resume@example.com",
            "phone": "+919876543210",
            "current_location": "Mumbai",
            "total_experience_months": 24,
            "target_roles": ["Java Developer"],
            "target_min_salary": 1200000
        }
        await client.post("/api/candidate/profile", json=profile_payload)

        # 2. Add verified fact
        import_payload = {
            "candidate_id": "cand_resume_api",
            "raw_text": "Java 17, Spring Boot, SQL",
            "auto_verify": True
        }
        await client.post("/api/candidate/facts/import", json=import_payload)

        # 3. Ingest job
        job_payload = {
            "source": "direct_ats",
            "raw_payload": {
                "id": "job_resume_001",
                "title": "Java Developer",
                "company": "ResumeCorp",
                "description": "Building Java Spring Boot microservices."
            }
        }
        res_job = await client.post("/api/jobs/ingest", json=job_payload)
        job_id = res_job.json()["id"]

        # 4. Trigger resume generation via API
        gen_payload = {
            "candidate_id": "cand_resume_api",
            "job_id": job_id
        }
        res_gen = await client.post("/api/resume/generate", json=gen_payload)
        assert res_gen.status_code == 200
        resume_data = res_gen.json()

        assert resume_data["candidate_id"] == "cand_resume_api"
        assert resume_data["job_id"] == job_id
        assert resume_data["integrity_status"] == "PASS"
        assert resume_data["pdf_path"].endswith(".pdf")

        # 5. Fetch resume metadata via GET API
        resume_id = resume_data["id"]
        res_get = await client.get(f"/api/resume/{resume_id}")
        assert res_get.status_code == 200
        assert res_get.json()["id"] == resume_id

        # 6. Download PDF file via GET API
        res_dl = await client.get(f"/api/resume/{resume_id}/download")
        assert res_dl.status_code == 200
        assert res_dl.headers["content-type"] == "application/pdf"
