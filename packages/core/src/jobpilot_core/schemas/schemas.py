import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict

class CandidateFactSchema(BaseModel):
    id: str
    candidate_id: str
    category: str
    value: str
    source: str
    verified: bool = False
    confidence: float = 1.0
    allowed_to_use: bool = True

    model_config = ConfigDict(from_attributes=True)


class CandidateProfileSchema(BaseModel):
    id: str
    user_id: str
    full_name: str
    email: str
    phone: str
    current_location: str
    preferred_locations: List[str]
    total_experience_months: int
    target_roles: List[str]
    target_min_salary: int
    target_max_salary: Optional[int] = None
    preferred_company_types: Optional[List[str]] = None
    work_authorization: str

    model_config = ConfigDict(from_attributes=True)


class JobSchema(BaseModel):
    id: str
    source: str
    source_job_id: str
    source_url: str
    title: str
    company_name: str
    company_domain: Optional[str] = None
    location: str
    remote_type: str
    experience_min: int = 0
    experience_max: Optional[int] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    description: str
    required_skills: List[str]
    employment_type: str
    posted_at: Optional[datetime.datetime] = None
    deadline: Optional[datetime.datetime] = None
    status: str

    model_config = ConfigDict(from_attributes=True)


class JobMatchSchema(BaseModel):
    id: str
    job_id: str
    candidate_id: str
    overall_match_score: float = Field(ge=0, le=100)
    skill_score: float
    experience_score: float
    role_score: float
    domain_score: float
    location_score: float
    compensation_score: float
    seniority_score: float
    decision: str
    matched_requirements: List[str]
    missing_requirements: List[str]
    hard_rejection_reason: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class HumanTaskSchema(BaseModel):
    id: str
    application_id: str
    task_type: str
    instructions: str
    target_url: str
    priority: str = "MEDIUM"
    status: str = "PENDING"

    model_config = ConfigDict(from_attributes=True)
