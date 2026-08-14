import uuid
import datetime
from typing import Dict, Any
from jobpilot_sources.base import BaseSourceAdapter

class NaukriAdapter(BaseSourceAdapter):
    """Adapter for Naukri platform (Strict Human-Assisted Mode for TOS compliance)."""

    def __init__(self):
        super().__init__("naukri")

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
