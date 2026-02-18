from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    Index
)
from sqlalchemy.orm import relationship
from backend.core.database import Base
from datetime import datetime


# =====================================================
# PERFORMANCE REVIEW TABLE
# =====================================================

class PerformanceReview(Base):
    __tablename__ = "performance_reviews"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    reviewer_id = Column(Integer, nullable=True)

    rating = Column(Float, nullable=False)
    comment = Column(String(500), nullable=True)
    review_cycle = Column(String(100), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    # ✅ CRITICAL FIX
    employee = relationship(
        "Employee",
        back_populates="performance_reviews"
    )


# =====================================================
# ATTENDANCE RECORD TABLE
# =====================================================

class AttendanceRecord(Base):
    __tablename__ = "attendance_records"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    date = Column(DateTime, nullable=False, index=True)

    status = Column(String(20), nullable=False, index=True)
    hours_worked = Column(Float, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("employee_id", "date", name="unique_employee_date"),
        CheckConstraint(
            "status IN ('present', 'absent', 'wfh', 'leave')",
            name="check_attendance_status"
        ),
        CheckConstraint(
            "hours_worked >= 0",
            name="check_hours_positive"
        ),
        Index("idx_employee_date", "employee_id", "date"),
    )

    employee = relationship(
        "Employee",
        back_populates="attendance_records"
    )
