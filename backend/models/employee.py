from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    CheckConstraint
)
from sqlalchemy.orm import relationship
from backend.core.database import Base
from datetime import datetime


class Employee(Base):
    __tablename__ = "employees"

    # ================= PRIMARY KEY =================
    id = Column(Integer, primary_key=True, index=True)

    # ================= BASIC INFO =================
    name = Column(String(150), nullable=False, index=True)
    role = Column(String(150), nullable=False, index=True)

    designation = Column(String(150))
    team = Column(String(150), index=True)
    region = Column(String(150), index=True)

    region_id = Column(Integer, ForeignKey("regions.id"), nullable=True)

    manager_id = Column(Integer, nullable=True)

    salary = Column(Float, nullable=True)

    status = Column(
        String(20),
        default="active",
        index=True
    )

    joining_date = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    # ================= RELATIONSHIPS =================

    attendance_records = relationship(
        "AttendanceRecord",
        back_populates="employee",
        cascade="all, delete-orphan"
    )

    tasks = relationship(
        "Task",
        back_populates="employee",
        cascade="all, delete-orphan"
    )

    performance_reviews = relationship(
        "PerformanceReview",
        back_populates="employee",
        cascade="all, delete-orphan"
    )

    payroll_records = relationship(
        "PayrollRecord",
        back_populates="employee",
        cascade="all, delete-orphan"
    )

    attrition_signals = relationship(
        "AttritionSignal",
        back_populates="employee",
        cascade="all, delete-orphan"
    )

    # ================= CONSTRAINTS =================

    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'inactive')",
            name="check_employee_status"
        ),
    )
