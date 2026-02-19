# =====================================================
# CENTRAL DATABASE EXPORT FILE (FINAL STABLE VERSION)
# =====================================================

from core.database import Base, get_db

# =========================
# IMPORT ALL MODELS EXACTLY
# =========================

from models.employee import Employee
from models.hiring import HiringPosition
from models.performance import PerformanceReview, AttendanceRecord
from models.region import Region
from models.scenario import Scenario, AttritionSignal
from models.workflow import PayrollRecord, ApprovalWorkflow, AuditLog

# IMPORTANT: File name is Task.py (capital T)
from models.Task import Task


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
