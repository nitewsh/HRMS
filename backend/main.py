from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import logging

from backend.core.database import Base, engine

# Routers (MUST match actual files inside backend/routers)
from .routers import (
    attrition,
    employee,
    governance,
    hiring,
    hroops,
    overview,
    performance,
    region,
    scenario,
    workforce,
    tasks,
    resume  # ✅ NEW: Resume Analyzer Router
)

app = FastAPI(
    title="Enterprise HR Intelligence Platform",
    version="7.0 Enterprise AI Integrated",
    description="Full Enterprise HR + AI + Governance + Workforce Intelligence Platform with Resume Intelligence Engine"
)

logging.basicConfig(level=logging.INFO)

# =========================
# CORS
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# Startup
# =========================
@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    logging.info("Database initialized successfully")

# =========================
# Health Check
# =========================
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow()
    }

# =========================
# Include Routers
# =========================
app.include_router(attrition.router)
app.include_router(employee.router)
app.include_router(governance.router)
app.include_router(hiring.router)
app.include_router(hroops.router)
app.include_router(overview.router)
app.include_router(performance.router)
app.include_router(region.router)
app.include_router(scenario.router)
app.include_router(workforce.router)
app.include_router(tasks.router)      # HR SQL Task System
app.include_router(resume.router)     # ✅ Resume Analyzer
