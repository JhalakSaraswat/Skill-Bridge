from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import Base, engine
from app.models import *  # noqa: F401,F403

from app.routers import (
    auth,
    students,
    companies,
    opportunities,
    applications,
    skills,
    assessments,
    feedback,
    admin,
    faculty,
    chat,
    ai_assessments,
    ml,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SkillBridge API",
    description="Portal for Academia-Industry Collaboration for Skill Mapping, Internships and Placement (SIH26044)",
    version="1.0.0",
)

allowed_origins = [
    settings.FRONTEND_URL,
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(set(allowed_origins)),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(students.router)
app.include_router(companies.router)
app.include_router(opportunities.router)
app.include_router(applications.router)
app.include_router(skills.router)
app.include_router(assessments.router)
app.include_router(feedback.router)
app.include_router(admin.router)
app.include_router(faculty.router)
app.include_router(chat.router)
app.include_router(ai_assessments.router)

# ============================================================
# MACHINE LEARNING ROUTER
# ============================================================

app.include_router(ml.router)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "SkillBridge API",
    }


@app.get("/api/v1/health")
def api_health():
    return {
        "status": "ok",
        "service": "SkillBridge API",
    }


@app.get("/")
def root():
    return {
        "message": "Welcome to the SkillBridge API. Visit /docs for API documentation."
    }