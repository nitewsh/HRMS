# =====================================================
# CENTRAL DATABASE EXPORT FILE (FINAL STABLE VERSION)
# =====================================================

from backend.core.database import Base, get_db

# =========================
# IMPORT ALL MODELS EXACTLY
# =========================

from backend.models.employee import Employee
from backend.models.hiring import HiringPosition
from backend.models.performance import PerformanceReview, AttendanceRecord
from backend.models.region import Region
from backend.models.scenario import Scenario, AttritionSignal
from backend.models.workflow import PayrollRecord, ApprovalWorkflow, AuditLog

# IMPORTANT: File name is Task.py (capital T)
from backend.models.Task import Task


# =====================================================
# EXPORTS FOR ROUTERS
# =====================================================

__all__ = [
    "Base",
    "get_db",

    # Core
    "Employee",
    "Task",

    # HR Ops
    "AttendanceRecord",

    # Performance
    "PerformanceReview",

    # Hiring
    "HiringPosition",

    # Region / Scenario
    "Region",
    "Scenario",
    "AttritionSignal",

    # Payroll / Workflow
    "PayrollRecord",
    "ApprovalWorkflow",

    # Governance
    "AuditLog",
]
