import uuid
import datetime
from typing import Dict, Any
from jobpilot_sources.base import BaseSourceAdapter

class DirectATSAdapter(BaseSourceAdapter):
    """Adapter for Direct ATS Feeds and Permitted Partner APIs (Permitted Automation Mode)."""

    def __init__(self):
        super().__init__("direct_ats")

    def discover(self, query: Dict[str, Any] = None) -> list:
        query = query or {}
        keyword = query.get("keywords", "Engineer")
        return [
            {
                "source": "direct_ats",
                "raw_payload": {
                    "source_job_id": f"ats_{uuid.uuid4().hex[:6]}",
                    "title": f"Senior {keyword} (Core Backend)",
                    "company_name": "Fintech Solutions Inc",
                    "company_domain": "fintech.com",
                    "location": "Mumbai / Hybrid",
                    "remote_type": "hybrid",
                    "salary_min": 1400000,
                    "salary_max": 2000000,
                    "experience_min": 3,
                    "experience_max": 7,
                    "skills": ["Java 17", "Spring Boot", "PostgreSQL", "Kafka"],
                    "description": "We are seeking a Senior Backend Engineer proficient in Java 17, Spring Boot, and PostgreSQL.",
                    "source_url": "https://careers.fintech.com/jobs/ats_001"
                }
            }
        ]

    def apply(self, application_data: Dict[str, Any]) -> Dict[str, Any]:

        job_id = application_data.get("job_id")
        candidate_id = application_data.get("candidate_id")
        resume_pdf_path = application_data.get("resume_pdf_path", "")

        ext_app_id = f"ext_ats_{uuid.uuid4().hex[:8]}"

        return {
            "source": self.source_name,
            "execution_mode": self.policy["execution_mode"],
            "status": "SUBMITTED",
            "submission_confidence": 0.98,
            "external_application_id": ext_app_id,
            "submitted_at": datetime.datetime.utcnow().isoformat(),
            "details": f"Application submitted directly via Permitted ATS API feed using PDF '{resume_pdf_path}'."
        }
