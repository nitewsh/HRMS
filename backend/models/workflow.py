from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from backend.core.database import Base
from datetime import datetime


# -------------------------------------------------
# APPROVAL WORKFLOW TABLE
# -------------------------------------------------

class ApprovalWorkflow(Base):
    __tablename__ = "approval_workflows"

    id = Column(Integer, primary_key=True, index=True)

    entity_type = Column(String)
    entity_id = Column(String)

    status = Column(String)
    approver_role = Column(String)

    created_at = Column(DateTime, default=datetime.utcnow)


# -------------------------------------------------
# PAYROLL RECORD TABLE
# -------------------------------------------------

class PayrollRecord(Base):
    __tablename__ = "payroll_records"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    base_salary = Column(Float)
    bonus = Column(Float, default=0.0)
    total_compensation = Column(Float)

    recorded_at = Column(DateTime, default=datetime.utcnow)

    employee = relationship(
        "Employee",
        back_populates="payroll_records"
    )


# -------------------------------------------------
# AUDIT LOG TABLE
# -------------------------------------------------

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)

    actor_id = Column(Integer, nullable=False, index=True)
    action = Column(String(150), nullable=False)

    entity = Column(String(150), nullable=False)
    entity_id = Column(Integer, nullable=False)

    timestamp = Column(DateTime, default=datetime.utcnow)
