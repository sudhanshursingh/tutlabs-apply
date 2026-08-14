from typing import Dict, Any

class SourcePolicyEngine:
    """Enforces strict platform TOS compliance and determines execution modes per job source."""

    POLICIES = {
        "direct_ats": {
            "source_name": "Direct ATS Feed / Permitted API",
            "execution_mode": "PERMITTED_AUTOMATION",
            "allowed_automation": "FULL",
            "human_approval_required": False,
            "tos_compliance_note": "Direct ATS feeds and permitted APIs allow end-to-end automated application submission."
        },
        "permitted_feed": {
            "source_name": "Permitted Partner Feed",
            "execution_mode": "PERMITTED_AUTOMATION",
            "allowed_automation": "FULL",
            "human_approval_required": False,
            "tos_compliance_note": "Partner API feeds with explicit TOS permission for programmatic submission."
        },
        "naukri": {
            "source_name": "Naukri",
            "execution_mode": "HUMAN_ASSISTED",
            "allowed_automation": "READ_ONLY_PREFILL",
            "human_approval_required": True,
            "tos_compliance_note": "Naukri TOS prohibits third-party automated applications. Operates strictly in Human-Assisted Mode with mandatory candidate final submission."
        },
        "linkedin": {
            "source_name": "LinkedIn",
            "execution_mode": "HUMAN_ASSISTED",
            "allowed_automation": "READ_ONLY_PREFILL",
            "human_approval_required": True,
            "tos_compliance_note": "LinkedIn TOS prohibits automated scraping and applying. Operates strictly in Human-Assisted Mode with human oversight."
        },
        "indeed": {
            "source_name": "Indeed",
            "execution_mode": "HUMAN_ASSISTED",
            "allowed_automation": "READ_ONLY_PREFILL",
            "human_approval_required": True,
            "tos_compliance_note": "Indeed TOS prohibits automated submissions. Operates strictly in Human-Assisted Mode."
        }
    }

    @classmethod
    def get_policy(cls, source: str) -> Dict[str, Any]:
        source_clean = source.lower().strip()
        return cls.POLICIES.get(source_clean, {
            "source_name": source,
            "execution_mode": "HUMAN_ASSISTED",
            "allowed_automation": "READ_ONLY",
            "human_approval_required": True,
            "tos_compliance_note": f"Unknown source '{source}' defaults to strict Human-Assisted Mode for safety."
        })

    @classmethod
    def is_automation_permitted(cls, source: str) -> bool:
        policy = cls.get_policy(source)
        return policy["execution_mode"] == "PERMITTED_AUTOMATION"
