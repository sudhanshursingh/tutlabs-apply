import re
from typing import Dict, Any, Tuple

class CompanyValidator:
    """Verifies corporate web presence, domain consistency, and email authenticity."""

    SUSPICIOUS_TLDS = [".xyz", ".top", ".club", ".work", ".info", ".online", ".site"]
    FREE_EMAIL_DOMAINS = ["gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "rediffmail.com"]

    @classmethod
    def validate_company(cls, company_name: str, company_domain: str = None, recruiter_email: str = None) -> Tuple[bool, int, list]:
        """
        Returns: (is_verified: bool, score: int 0-100, signals: list)
        """
        signals = []
        score = 100

        if not company_name or company_name.lower() in ["unknown company", "no company llc", "private"]:
            signals.append("Missing or generic company name")
            score -= 40

        if company_domain:
            domain_clean = company_domain.lower().strip()
            if any(domain_clean.endswith(tld) for tld in cls.SUSPICIOUS_TLDS):
                signals.append(f"Suspicious top-level domain: {company_domain}")
                score -= 30
            else:
                signals.append("Valid corporate domain format")
        else:
            signals.append("No official company domain provided")
            score -= 20

        if recruiter_email:
            email_domain = recruiter_email.split("@")[-1].lower() if "@" in recruiter_email else ""
            if email_domain in cls.FREE_EMAIL_DOMAINS:
                signals.append(f"Free email provider used by recruiter: {recruiter_email}")
                score -= 30
            elif company_domain and email_domain != company_domain.lower():
                signals.append(f"Recruiter email domain ({email_domain}) mismatch with corporate domain ({company_domain})")
                score -= 20

        score = max(0, score)
        is_verified = (score >= 60)
        return is_verified, score, signals
