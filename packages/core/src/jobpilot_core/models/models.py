import datetime
from typing import Optional
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text
)
from sqlalchemy.orm import relationship
from jobpilot_core.db.database import Base

class UserModel(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class CandidateProfileModel(Base):
    __tablename__ = "candidate_profiles"


    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    current_location = Column(String, nullable=False)
    preferred_locations = Column(Text, nullable=False)  # JSON list
    total_experience_months = Column(Integer, nullable=False)
    target_roles = Column(Text, nullable=False)        # JSON list
    target_min_salary = Column(Integer, nullable=False)
    target_max_salary = Column(Integer, nullable=True)
    preferred_company_types = Column(Text, nullable=True) # JSON list
    work_authorization = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    facts = relationship("CandidateFactModel", back_populates="candidate", cascade="all, delete-orphan")
    applications = relationship("ApplicationModel", back_populates="candidate")


class CandidateFactModel(Base):
    __tablename__ = "candidate_facts"

    id = Column(String, primary_key=True)
    candidate_id = Column(String, ForeignKey("candidate_profiles.id"), nullable=False)
    category = Column(String, nullable=False) # skill, employer, achievement, education, project
    value = Column(Text, nullable=False)
    source = Column(String, nullable=False)   # candidate_resume, candidate_input
    verified = Column(Boolean, default=False, nullable=False)
    confidence = Column(Float, default=1.0)
    allowed_to_use = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    candidate = relationship("CandidateProfileModel", back_populates="facts")


class JobModel(Base):
    __tablename__ = "jobs"

    id = Column(String, primary_key=True)
    source = Column(String, nullable=False)
    source_job_id = Column(String, nullable=False)
    source_url = Column(Text, nullable=False)
    title = Column(String, nullable=False)
    company_name = Column(String, nullable=False)
    company_domain = Column(String, nullable=True)
    location = Column(String, nullable=False)
    remote_type = Column(String, nullable=False)
    experience_min = Column(Integer, default=0)
    experience_max = Column(Integer, nullable=True)
    salary_min = Column(Integer, nullable=True)
    salary_max = Column(Integer, nullable=True)
    description = Column(Text, nullable=False)
    required_skills = Column(Text, nullable=False) # JSON list
    employment_type = Column(String, nullable=False)
    posted_at = Column(DateTime, nullable=True)
    deadline = Column(DateTime, nullable=True)
    discovered_at = Column(DateTime, default=datetime.datetime.utcnow)
    last_verified_at = Column(DateTime, default=datetime.datetime.utcnow)
    status = Column(String, nullable=False) # DISCOVERED, NORMALIZED, VALIDATED, QUALIFIED, REJECTED, EXPIRED

    snapshots = relationship("JobSnapshotModel", back_populates="job", cascade="all, delete-orphan")
    validation = relationship("JobValidationModel", uselist=False, back_populates="job", foreign_keys="[JobValidationModel.job_id]", cascade="all, delete-orphan")
    match = relationship("JobMatchModel", uselist=False, back_populates="job", cascade="all, delete-orphan")
    applications = relationship("ApplicationModel", back_populates="job")


class JobSnapshotModel(Base):
    __tablename__ = "job_snapshots"

    id = Column(String, primary_key=True)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=False)
    raw_payload = Column(Text, nullable=False) # JSON string
    captured_at = Column(DateTime, default=datetime.datetime.utcnow)

    job = relationship("JobModel", back_populates="snapshots")



class JobValidationModel(Base):
    __tablename__ = "job_validations"

    id = Column(String, primary_key=True)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=False, unique=True)
    freshness_score = Column(Integer, nullable=False)
    company_verified = Column(Boolean, nullable=False, default=False)
    scam_risk_score = Column(Integer, nullable=False, default=0)
    is_expired = Column(Boolean, default=False)
    is_duplicate = Column(Boolean, default=False)
    duplicate_of_job_id = Column(String, ForeignKey("jobs.id"), nullable=True)
    validation_reasons = Column(Text, nullable=False) # JSON list
    validated_at = Column(DateTime, default=datetime.datetime.utcnow)

    job = relationship("JobModel", foreign_keys=[job_id], back_populates="validation")


class JobMatchModel(Base):
    __tablename__ = "job_matches"

    id = Column(String, primary_key=True)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=False, unique=True)
    candidate_id = Column(String, ForeignKey("candidate_profiles.id"), nullable=False)
    overall_match_score = Column(Float, nullable=False)
    skill_score = Column(Float, nullable=False)
    experience_score = Column(Float, nullable=False)
    role_score = Column(Float, nullable=False)
    domain_score = Column(Float, nullable=False)
    location_score = Column(Float, nullable=False)
    compensation_score = Column(Float, nullable=False)
    seniority_score = Column(Float, nullable=False)
    decision = Column(String, nullable=False) # PRIORITY, HIGH, MEDIUM, REVIEW, REJECT
    matched_requirements = Column(Text, nullable=False) # JSON list
    missing_requirements = Column(Text, nullable=False) # JSON list
    hard_rejection_reason = Column(Text, nullable=True)
    calculated_at = Column(DateTime, default=datetime.datetime.utcnow)

    job = relationship("JobModel", back_populates="match")


class ApplicationModel(Base):
    __tablename__ = "applications"

    id = Column(String, primary_key=True)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=False)
    candidate_id = Column(String, ForeignKey("candidate_profiles.id"), nullable=False)
    source = Column(String, nullable=False)
    resume_version_id = Column(String, nullable=False)
    match_score = Column(Float, nullable=False)
    validation_score = Column(Float, nullable=False)
    application_method = Column(String, nullable=False) # PERMITTED_AUTOMATION, HUMAN_ASSISTED
    status = Column(String, nullable=False)
    submitted_at = Column(DateTime, nullable=True)
    submission_confidence = Column(Float, nullable=True)
    external_application_id = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    job = relationship("JobModel", back_populates="applications")
    candidate = relationship("CandidateProfileModel", back_populates="applications")
    tasks = relationship("HumanTaskModel", back_populates="application", cascade="all, delete-orphan")
    events = relationship("ApplicationEventModel", back_populates="application", cascade="all, delete-orphan")


class HumanTaskModel(Base):
    __tablename__ = "human_tasks"

    id = Column(String, primary_key=True)
    application_id = Column(String, ForeignKey("applications.id"), nullable=False)
    task_type = Column(String, nullable=False) # LOGIN, CAPTCHA, OTP, REVIEW, SCREENING_QUESTION, SUBMIT
    instructions = Column(Text, nullable=False)
    screenshot_path = Column(String, nullable=True)
    target_url = Column(Text, nullable=False)
    priority = Column(String, nullable=False, default="MEDIUM")
    status = Column(String, nullable=False, default="PENDING")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    application = relationship("ApplicationModel", back_populates="tasks")


class ApplicationEventModel(Base):
    __tablename__ = "application_events"

    id = Column(String, primary_key=True)
    application_id = Column(String, ForeignKey("applications.id"), nullable=False)
    event_type = Column(String, nullable=False) # JOB_DISCOVERED, MATCH_CALCULATED, RESUME_GENERATED, SUBMISSION_COMPLETED
    payload = Column(Text, nullable=False)     # JSON string
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    application = relationship("ApplicationModel", back_populates="events")


class ResumeVersionModel(Base):
    __tablename__ = "resume_versions"

    id = Column(String, primary_key=True)
    candidate_id = Column(String, ForeignKey("candidate_profiles.id"), nullable=False)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=False)
    variant_used = Column(String, nullable=False)
    pdf_path = Column(String, nullable=False)
    integrity_status = Column(String, nullable=False) # PASS or FAIL
    integrity_violations = Column(Text, nullable=True) # JSON list
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class PlatformCredentialModel(Base):
    __tablename__ = "platform_credentials"

    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False)
    platform_name = Column(String, nullable=False) # naukri, linkedin, direct_ats, etc.
    credentials_json = Column(Text, nullable=False) # Encrypted / structured JSON
    is_active = Column(Boolean, default=True, nullable=False)
    last_connected_at = Column(DateTime, default=datetime.datetime.utcnow)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


