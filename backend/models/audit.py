"""
Central export file for all SQLAlchemy models.
Routers import from here.
Models live inside models folder.
"""

from core.database import Base, get_db

# Import all models from models folder
from models.employee import Employee
from models.performance import PerformanceReview
from models.region import Region
from models.scenario import Scenario, AttritionSignal
from models.workflow import PayrollRecord

# Optional Imports (Safe Guards)

# If AttendanceRecord is inside performance.py
try:
    from models.performance import AttendanceRecord
except Exception:
    AttendanceRecord = None

# If Task is inside employee.py
try:
    from models.employee import Task
except Exception:
    Task = None

# If AuditLog exists inside workflow or performance
try:
    from models.workflow import AuditLog
except Exception:
    try:
        from models.performance import AuditLog
    except Exception:
        AuditLog = None


__all__ = [
    "Base",
    "get_db",
    "Employee",
    "PerformanceReview",
    "Region",
    "Scenario",
    "AttritionSignal",
    "PayrollRecord",
    "AttendanceRecord",
    "Task",
    "AuditLog",
]
