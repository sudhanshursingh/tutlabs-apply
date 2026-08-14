import uuid
import datetime
from typing import Dict, Any
from jobpilot_sources.base import BaseSourceAdapter

class NaukriAdapter(BaseSourceAdapter):
    """Adapter for Naukri platform (Strict Human-Assisted Mode for TOS compliance)."""

    def __init__(self):
        super().__init__("naukri")

    def discover(self, query: Dict[str, Any] = None) -> list:
        query = query or {}
        keyword = query.get("keywords", "Software Engineer")
        return [
            {
                "source": "naukri",
                "raw_payload": {
                    "source_job_id": f"nk_{uuid.uuid4().hex[:6]}",
                    "title": f"Lead {keyword} - High Scale Platform",
                    "company_name": "CloudScale Systems",
                    "company_domain": "cloudscale.io",
                    "location": "Bangalore / Remote",
                    "remote_type": "remote",
                    "salary_min": 1800000,
                    "salary_max": 2800000,
                    "experience_min": 4,
                    "experience_max": 8,
                    "skills": ["Java 17", "Spring Boot", "AWS", "Docker"],
                    "description": "Looking for Lead Software Engineer skilled in Java 17, Spring Boot, Microservices, and Cloud Architecture.",
                    "source_url": "https://naukri.com/job/nk_001"
                }
            }
        ]

    def apply(self, application_data: Dict[str, Any]) -> Dict[str, Any]:

        job_id = application_data.get("job_id")
        candidate_id = application_data.get("candidate_id")

        task_id = f"task_{uuid.uuid4().hex[:8]}"

        return {
            "source": self.source_name,
            "execution_mode": self.policy["execution_mode"],
            "status": "HUMAN_INTERVENTION_REQUIRED",
            "submission_confidence": None,
            "external_application_id": None,
            "human_task": {
                "task_id": task_id,
                "task_type": "SUBMIT",
                "instructions": "Naukri Terms of Service prohibit third-party automated submissions. Please review the tailored resume and complete submission in browser.",
                "target_url": f"https://naukri.com/job/{job_id}",
                "priority": "HIGH"
            },
            "details": "Paused execution for mandatory human candidate authorization and manual submission."
        }
