"""
Central export file for all SQLAlchemy models.
Routers import from here.
Models live inside backend/models.
"""

from backend.core.database import Base, get_db

# Import all models from models folder
from backend.models.employee import Employee
from backend.models.performance import PerformanceReview
from backend.models.region import Region
from backend.models.scenario import Scenario, AttritionSignal
from backend.models.workflow import PayrollRecord

# If AttendanceRecord is inside performance.py
try:
    from backend.models.performance import AttendanceRecord
except:
    AttendanceRecord = None

# If Task is inside employee.py
try:
    from backend.models.employee import Task
except:
    Task = None

# If AuditLog exists inside workflow or performance
try:
    from backend.models.workflow import AuditLog
except:
    try:
        from backend.models.performance import AuditLog
    except:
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
