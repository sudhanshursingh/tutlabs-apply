import re
from typing import Dict, Any, List

class JobNormalizer:
    """Normalizes job postings from diverse raw source schemas into standardized Job models."""

    @staticmethod
    def normalize_company_name(name: str) -> str:
        if not name:
            return "Unknown Company"
        # Strip common legal entity suffixes for normalization matching
        cleaned = re.sub(r"\b(Inc|Pvt|Ltd|LLC|Corp|Corporation|Private Limited|Technologies|Solutions|Group)\b", "", name, flags=re.IGNORECASE)
        cleaned = re.sub(r"[^\w\s]", "", cleaned)
        return " ".join(cleaned.split()).strip()

    @staticmethod
    def extract_experience(raw_exp: Any) -> (int, int):
        if isinstance(raw_exp, (int, float)):
            return int(raw_exp), int(raw_exp) + 2
        if isinstance(raw_exp, dict):
            return int(raw_exp.get("min", 0)), int(raw_exp.get("max", 5))
        if isinstance(raw_exp, str):
            match = re.search(r"(\d+)\s*[-to]*\s*(\d+)?", raw_exp)
            if match:
                exp_min = int(match.group(1))
                exp_max = int(match.group(2)) if match.group(2) else exp_min + 2
                return exp_min, exp_max
        return 0, 5

    @staticmethod
    def extract_remote_type(raw_location: str, raw_description: str) -> str:
        combined = f"{raw_location} {raw_description}".lower()
        if "remote" in combined or "work from home" in combined or "wfh" in combined:
            return "remote"
        if "hybrid" in combined:
            return "hybrid"
        return "onsite"

    @staticmethod
    def extract_skills(description: str, raw_skills: List[str] = None) -> List[str]:
        skills = set(raw_skills or [])
        known_tech = [
            "Java", "Spring Boot", "SQL", "PostgreSQL", "MySQL", "Python", "FastAPI",
            "Playwright", "Selenium", "Docker", "Kubernetes", "AWS", "Kafka", "REST API",
            "Microservices", "JavaScript", "TypeScript", "React", "Next.js", "CI/CD"
        ]
        for tech in known_tech:
            pattern = rf"\b{re.escape(tech)}\b"
            if re.search(pattern, description, re.IGNORECASE):
                skills.add(tech)
        return sorted(list(skills))

    @classmethod
    def normalize(cls, raw_job: Dict[str, Any], source: str = "unknown") -> Dict[str, Any]:
        title = raw_job.get("title") or raw_job.get("job_title") or "Software Engineer"
        company_name = raw_job.get("company_name") or raw_job.get("company") or "Unknown Company"
        company_domain = raw_job.get("company_domain") or raw_job.get("domain")
        location = raw_job.get("location") or raw_job.get("city") or "India"
        description = raw_job.get("description") or raw_job.get("jd") or ""

        exp_min, exp_max = cls.extract_experience(raw_job.get("experience") or raw_job.get("experience_min"))
        remote_type = cls.extract_remote_type(location, description)
        skills = cls.extract_skills(description, raw_job.get("required_skills") or raw_job.get("skills"))

        return {
            "source": source,
            "source_job_id": str(raw_job.get("id") or raw_job.get("job_id") or raw_job.get("source_job_id") or "raw_001"),
            "source_url": raw_job.get("url") or raw_job.get("source_url") or "https://example.com/job",
            "title": title.strip(),
            "company_name": company_name.strip(),
            "normalized_company_name": cls.normalize_company_name(company_name),
            "company_domain": company_domain,
            "location": location.strip(),
            "remote_type": remote_type,
            "experience_min": exp_min,
            "experience_max": exp_max,
            "salary_min": raw_job.get("salary_min"),
            "salary_max": raw_job.get("salary_max"),
            "description": description.strip(),
            "required_skills": skills,
            "employment_type": raw_job.get("employment_type") or "full_time",
            "status": "NORMALIZED"
        }
