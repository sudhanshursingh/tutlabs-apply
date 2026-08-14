import re
from typing import Dict, Any, Tuple, List

class FraudDetector:
    """Detects job scams, fraudulent payment requests, and suspicious recruiter manipulation."""

    SCAM_PAYMENT_PATTERNS = [
        r"registration\s*fee", r"processing\s*fee", r"security\s*deposit", r"pay\s*rupees",
        r"payment\s*required", r"charge\s*for\s*interview", r"refundable\s*deposit", r"pay\s*₹"
    ]

    FINANCIAL_INFO_PATTERNS = [
        r"bank\s*account\s*details", r"credit\s*card", r"debit\s*card", r"otp\s*verification",
        r"bank\s*passbook", r"send\s*cvv"
    ]

    NO_INTERVIEW_PATTERNS = [
        r"no\s*interview", r"guaranteed\s*job", r"guaranteed\s*placement", r"direct\s*joining\s*without\s*interview",
        r"instant\s*offer\s*letter"
    ]

    URGENCY_MANIPULATION_PATTERNS = [
        r"urgent\s*hiring\s*today\s*only", r"apply\s*within\s*1\s*hour", r"limited\s*seats\s*left"
    ]

    @classmethod
    def calculate_scam_risk(cls, job_data: Dict[str, Any]) -> Tuple[int, bool, List[str]]:
        """
        Calculates scam risk score (0-100).
        Returns: (scam_risk_score: int, is_scam: bool, detected_signals: list)
        Risk thresholds:
          0-20: LOW
          21-40: MEDIUM
          41-60: HIGH
          61+: BLOCK (scam suspected)
        """
        title = job_data.get("title", "")
        description = job_data.get("description", "")
        combined_text = f"{title} {description}".lower()
        company_name = job_data.get("company_name", "").lower()
        salary_min = job_data.get("salary_min") or 0
        salary_max = job_data.get("salary_max") or 0
        exp_min = job_data.get("experience_min") or 0

        risk_score = 0
        signals = []

        # 1. Check for payment request patterns (CRITICAL SIGNAL +60)
        for pattern in cls.SCAM_PAYMENT_PATTERNS:
            if re.search(pattern, combined_text):
                risk_score += 60
                signals.append(f"Payment or fee request detected: '{pattern}'")
                break

        # 2. Check for personal bank info request (CRITICAL SIGNAL +60)
        for pattern in cls.FINANCIAL_INFO_PATTERNS:
            if re.search(pattern, combined_text):
                risk_score += 60
                signals.append("Personal bank/financial details requested")
                break

        # 3. Check for guaranteed job / no interview (+35)
        for pattern in cls.NO_INTERVIEW_PATTERNS:
            if re.search(pattern, combined_text):
                risk_score += 35
                signals.append("Guaranteed job / No interview promise detected")
                break

        # 4. Check for unrealistic salary anomaly (+40)
        if exp_min == 0 and (salary_min > 3000000 or salary_max > 5000000):
            risk_score += 40
            signals.append(f"Unrealistic compensation anomaly for 0 YOE: ₹{salary_max:,}")

        if re.search(r"(\b50,?000\s*\/\s*day|\b10,?000\s*\/\s*day|\bearn\s*daily\b)", combined_text):
            risk_score += 40
            signals.append("Unrealistic daily earnings promise detected")

        # 5. Check for missing / fake company name (+25)
        if not company_name or company_name in ["no company llc", "unknown company", "private"]:
            risk_score += 25
            signals.append("Missing or fake employer company name")

        # 6. Check for suspicious URL TLD in source URL (+30)
        source_url = job_data.get("source_url", "").lower()
        if any(source_url.endswith(tld) or (tld + "/") in source_url for tld in [".xyz", ".top", ".club"]):
            risk_score += 30
            signals.append("Posting hosted on suspicious web domain (.xyz/.top)")

        risk_score = min(100, risk_score)
        is_scam = (risk_score >= 61)

        if not signals:
            signals.append("No scam signals detected - listing appears legitimate")

        return risk_score, is_scam, signals
