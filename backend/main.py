from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from datetime import datetime
import logging

from core.database import Base, engine
from seed import seed_data

# 🔥 ONLY import new model explicitly to register table
from models.attrition_history import AttritionHistory

# Routers
from routers import (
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
    resume,
    auth
)

# =====================================================
# LOGGING CONFIGURATION
# =====================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger("INNODATICS_BACKEND")

# =====================================================
# LIFESPAN (Startup / Shutdown)
# =====================================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("🚀 Starting INNODATICS Backend...")

    # Ensure tables exist (including attrition_history)
    Base.metadata.create_all(bind=engine)
    logger.info("✅ Database tables verified.")

    # Seed database if needed
    try:
        seed_data()
        logger.info("✅ Seed data checked.")
    except Exception as e:
        logger.warning(f"Seed skipped: {e}")

    yield

    logger.info("🛑 Backend shutting down...")

# =====================================================
# APP INITIALIZATION
# =====================================================

app = FastAPI(
    title="INNODATICS - Enterprise HR Intelligence Platform",
    version="11.0 Enterprise Trend Enabled",
    description="AI-Powered Workforce, Governance, Attrition, Talent & Resume Intelligence Platform",
    lifespan=lifespan
)

# =====================================================
# CORS CONFIGURATION
# =====================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================================
# ROOT ENDPOINT
# =====================================================

@app.get("/")
def root():
    return {
        "message": "INNODATICS Enterprise HR Intelligence Backend Running",
        "version": "11.0",
        "docs": "/docs"
    }

# =====================================================
# HEALTH CHECK
# =====================================================

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "INNODATICS Backend",
        "timestamp": datetime.utcnow()
    }

# =====================================================
# ROUTER REGISTRATION
# =====================================================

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
app.include_router(tasks.router)
app.include_router(resume.router)

# Auth router
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])