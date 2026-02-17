from sqlalchemy import Column, Integer, String, Float, DateTime
from backend.core.database import Base
from datetime import datetime


# -------------------------------------------------
# APPROVAL WORKFLOW TABLE
# -------------------------------------------------

class ApprovalWorkflow(Base):
    __tablename__ = "approval_workflows"

    id = Column(Integer, primary_key=True)
    entity_type = Column(String)
    entity_id = Column(String)
    status = Column(String)  # Pending / Approved / Rejected
    approver_role = Column(String)


# -------------------------------------------------
# PAYROLL RECORD TABLE
# -------------------------------------------------

class PayrollRecord(Base):
    __tablename__ = "payroll_records"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(Integer, index=True)
    base_salary = Column(Float)
    bonus = Column(Float, default=0.0)
    total_compensation = Column(Float)

    recorded_at = Column(DateTime, default=datetime.utcnow)
