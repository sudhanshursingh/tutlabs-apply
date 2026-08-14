from typing import Dict, Any

class ResumeVariantSelector:
    """Selects the optimal master resume variant based on job title and domain requirements."""

    VARIANTS = {
        "java_backend": "Java Backend Engineer Variant",
        "sdet": "SDET & Automation Engineer Variant",
        "fullstack": "Full Stack Engineer Variant",
        "banking": "Banking & Fintech Software Engineer Variant"
    }

    @classmethod
    def select_variant(cls, job_title: str, job_description: str = "") -> str:
        title_lower = job_title.lower()
        desc_lower = job_description.lower()

        if "sdet" in title_lower or "automation" in title_lower or "qa" in title_lower:
            return "sdet"
        elif "banking" in desc_lower or "fintech" in desc_lower or "payment" in desc_lower:
            return "banking"
        elif "full stack" in title_lower or "fullstack" in title_lower or "frontend" in desc_lower:
            return "fullstack"
        else:
            return "java_backend"
