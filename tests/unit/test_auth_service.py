import pytest
from jobpilot_core.services.auth_service import AuthService

@pytest.mark.asyncio
async def test_auth_signup_and_login():
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
    from jobpilot_core.db.database import Base

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as db_session:
        # 1. Register User
        res = await AuthService.register_user(
            db_session, email="alice@example.com", password="Password123!", full_name="Alice User"
        )
        assert res["email"] == "alice@example.com"
        assert res["user_id"].startswith("usr_")
        assert res["candidate_id"].startswith("cand_")
        assert "auth_token" in res

        # 2. Login User
        login_res = await AuthService.login_user(
            db_session, email="alice@example.com", password="Password123!"
        )
        assert login_res["user_id"] == res["user_id"]
        assert login_res["candidate_id"] == res["candidate_id"]

        # 3. Invalid Login
        with pytest.raises(ValueError, match="Invalid email or password"):
            await AuthService.login_user(db_session, email="alice@example.com", password="WrongPassword")
