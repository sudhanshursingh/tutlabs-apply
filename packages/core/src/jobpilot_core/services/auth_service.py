import uuid
import hashlib
import hmac
import datetime
from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from jobpilot_core.models.models import UserModel, CandidateProfileModel
from jobpilot_core.services.candidate_service import CandidateService

SECRET_SALT = "jobpilot_auth_salt_2026"

class AuthService:
    """Service handling User Registration, Authentication, and Account Profiles."""

    @staticmethod
    def hash_password(password: str) -> str:
        return hmac.new(SECRET_SALT.encode(), password.encode(), hashlib.sha256).hexdigest()

    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        return hmac.compare_digest(AuthService.hash_password(password), password_hash)

    @classmethod
    async def register_user(
        cls,
        db: AsyncSession,
        email: str,
        password: str,
        full_name: str
    ) -> Dict[str, Any]:
        email_clean = email.lower().strip()
        stmt = select(UserModel).where(UserModel.email == email_clean)
        res = await db.execute(stmt)
        if res.scalar_one_or_none():
            raise ValueError(f"User with email '{email_clean}' already exists")

        user_id = f"usr_{uuid.uuid4().hex[:8]}"
        pwd_hash = cls.hash_password(password)

        user = UserModel(
            id=user_id,
            email=email_clean,
            password_hash=pwd_hash,
            full_name=full_name.strip() or "JobPilot Candidate",
            created_at=datetime.datetime.utcnow()
        )
        db.add(user)

        # Auto-create linked initial candidate profile
        candidate_id = f"cand_{user_id[4:]}"
        profile = await CandidateService.create_or_update_profile(db, {
            "id": candidate_id,
            "user_id": user_id,
            "full_name": user.full_name,
            "email": email_clean,
            "phone": "",
            "current_location": "",
            "preferred_locations": [],
            "total_experience_months": 0,
            "target_roles": [],
            "target_min_salary": 0,
            "work_authorization": "Eligible"
        })

        await db.commit()
        await db.refresh(user)

        return {
            "user_id": user.id,
            "candidate_id": profile.id,
            "email": user.email,
            "full_name": user.full_name,
            "auth_token": f"token_{user.id}_{uuid.uuid4().hex[:12]}"
        }

    @classmethod
    async def login_user(
        cls,
        db: AsyncSession,
        email: str,
        password: str
    ) -> Dict[str, Any]:
        email_clean = email.lower().strip()
        stmt = select(UserModel).where(UserModel.email == email_clean)
        res = await db.execute(stmt)
        user = res.scalar_one_or_none()

        if not user or not cls.verify_password(password, user.password_hash):
            raise ValueError("Invalid email or password")

        # Fetch associated candidate profile
        prof_stmt = select(CandidateProfileModel).where(CandidateProfileModel.user_id == user.id)
        prof_res = await db.execute(prof_stmt)
        profile = prof_res.scalar_one_or_none()

        candidate_id = profile.id if profile else f"cand_{user.id[4:]}"

        return {
            "user_id": user.id,
            "candidate_id": candidate_id,
            "email": user.email,
            "full_name": user.full_name,
            "auth_token": f"token_{user.id}_{uuid.uuid4().hex[:12]}"
        }
