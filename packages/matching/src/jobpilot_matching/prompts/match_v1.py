from typing import List, Optional
from pydantic import BaseModel, Field

class MatchPromptV1:
    VERSION = "match_v1"

    SYSTEM_PROMPT = """
You are an expert recruitment analyst. Evaluate Candidate vs Job Description fit based strictly on verified candidate facts. Do NOT invent candidate experience, skills, or certifications.
Output JSON adhering strictly to the MatchResultSchema.
"""

class MatchResultSchema(BaseModel):
    overall_match_score: float = Field(ge=0, le=100, description="Overall match score (0-100)")
    decision: str = Field(description="PRIORITY, HIGH, MEDIUM, REVIEW, or REJECT")
    matched_requirements: List[str]
    missing_requirements: List[str]
    hard_failures: List[str] = []
    rationale: str
    confidence: float = Field(ge=0, le=1.0)
