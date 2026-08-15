from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from jobpilot_core.config import settings
from jobpilot_core.db.database import init_db, get_db
from jobpilot_api.routes import auth, candidate, jobs, validation, matching, resume, applications, sources, tasks, analytics, worker

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize Database
    await init_db()
    yield
    # Shutdown logic if needed

app = FastAPI(
    title="JobPilot API Engine",
    description="AI Job Acquisition & Application Automation Engine Backend",
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(auth.router)
app.include_router(candidate.router)
app.include_router(jobs.router)
app.include_router(validation.router)
app.include_router(matching.router)
app.include_router(resume.router)
app.include_router(applications.router)
app.include_router(sources.router)
app.include_router(tasks.router)
app.include_router(analytics.router)
app.include_router(worker.router)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "name": "JobPilot API Engine",
        "version": "0.1.0",
        "status": "operational",
        "docs": "/docs"
    }

@app.get("/api/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(text("SELECT 1"))
        db_status = "healthy" if result.scalar() == 1 else "unhealthy"
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    return {
        "status": "ok",
        "environment": settings.ENVIRONMENT,
        "database": db_status
    }
