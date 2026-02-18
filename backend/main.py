from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import logging

from backend.core.database import Base, engine
from backend.seed import seed_data

# Routers
from backend.routers import (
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
    resume
)

# =====================================================
# LOGGING CONFIGURATION
# =====================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# =====================================================
# APP INITIALIZATION
# =====================================================

app = FastAPI(
    title="INNODATICS - Enterprise HR Intelligence Platform",
    version="8.0 Enterprise Stable",
    description="AI-Powered Workforce, Governance, Attrition, Talent & Resume Intelligence Platform"
)

# =====================================================
# CORS CONFIGURATION
# =====================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Change in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================================
# STARTUP EVENT
# =====================================================

@app.on_event("startup")
def startup_event():
    logger.info("Initializing database...")

    # Create tables
    Base.metadata.create_all(bind=engine)

    # Seed database safely
    seed_data()

    logger.info("Backend started successfully.")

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
