from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Text,
    Float,
    create_engine,
    event,
    ForeignKey,
    Index
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# =====================================================
# DATABASE CONFIG
# =====================================================
DATABASE_URL = "sqlite:///./hr_system.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False, "timeout": 30}
)

@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL;")
    cursor.execute("PRAGMA synchronous=NORMAL;")
    cursor.close()

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

# =====================================================
# CORE ORGANIZATION / IDENTITY
# =====================================================
class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)
    role = Column(String, nullable=False)  # HR / Manager / Employee

    designation = Column(String)
    team = Column(String, index=True)
    region = Column(String)

    manager_id = Column(Integer, nullable=True)

    joining_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="active")

Index("idx_employee_team", Employee.team)

# =====================================================
# ACTION CENTER (TASKS / APPROVALS)
# =====================================================
class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(Integer, index=True)
    manager_id = Column(Integer, index=True)

    description = Column(String)
    status = Column(String, default="Assigned")

    employee_comment = Column(String, nullable=True)
    manager_comment = Column(String, nullable=True)
    rating = Column(Integer, nullable=True)

    type = Column(String, default="task")
    sla_hours = Column(Integer, default=24)
    region = Column(String)

    created_at = Column(DateTime, default=datetime.utcnow)

Index("idx_task_employee", Task.employee_id)
Index("idx_task_manager", Task.manager_id)

# =====================================================
# TALENT ACQUISITION (RESUME ANALYZER)
# =====================================================
class ResumeAnalysis(Base):
    __tablename__ = "resume_analysis"

    id = Column(Integer, primary_key=True, index=True)

    jd = Column(Text)
    folder_path = Column(String)

    filters = Column(Text)  # JSON
    results = Column(Text)  # JSON

    created_at = Column(DateTime, default=datetime.utcnow)

# =====================================================
# HIRING (SPREADSHEET READY)
# =====================================================
class HiringPosition(Base):
    __tablename__ = "hiring_positions"

    id = Column(Integer, primary_key=True, index=True)

    role = Column(String, nullable=False)
    department = Column(String, index=True)
    location = Column(String)

    status = Column(String)  # Open / Closed / On Hold
    budget = Column(Float)

    candidates_in_pipeline = Column(Integer, default=0)
    offers_released = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)

Index("idx_hiring_department", HiringPosition.department)

# =====================================================
# PERFORMANCE MANAGEMENT
# =====================================================
class PerformanceReview(Base):
    __tablename__ = "performance_reviews"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(Integer, index=True)
    reviewer_id = Column(Integer)

    rating = Column(Integer)  # 1–5
    comment = Column(Text)

    review_cycle = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

Index("idx_performance_employee", PerformanceReview.employee_id)

# =====================================================
# ATTRITION / RISK SIGNALS
# =====================================================
class AttritionSignal(Base):
    __tablename__ = "attrition_signals"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(Integer, index=True)

    risk_level = Column(String)  # Low / Medium / High
    driver = Column(String)

    computed_at = Column(DateTime, default=datetime.utcnow)

# =====================================================
# GOVERNANCE / AUDIT LOGS
# =====================================================
class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)

    actor_id = Column(Integer)
    action = Column(String)

    entity = Column(String)
    entity_id = Column(Integer)

    timestamp = Column(DateTime, default=datetime.utcnow)

# =====================================================
# ATTENDANCE (WORKDAY TIME TRACKING)
# =====================================================
class AttendanceRecord(Base):
    __tablename__ = "attendance_records"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(Integer, index=True)

    date = Column(String)  # YYYY-MM-DD
    status = Column(String)  # Present / Absent / WFH / Leave
    hours_worked = Column(Float, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)

Index("idx_attendance_employee", AttendanceRecord.employee_id)

# =====================================================
# PAYROLL (WORKDAY PAYROLL)
# =====================================================
class PayrollRecord(Base):
    __tablename__ = "payroll_records"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(Integer, index=True)

    month = Column(String)  # 2025-01
    base_salary = Column(Float)
    payable_days = Column(Integer)
    paid_amount = Column(Float)

    status = Column(String, default="Processed")
    paid_at = Column(DateTime, default=datetime.utcnow)

Index("idx_payroll_employee", PayrollRecord.employee_id)

# =====================================================
# CREATE ALL TABLES
# =====================================================
Base.metadata.create_all(bind=engine)

print("USING DATABASE:", engine.url.database)

# =====================================================
# DEPENDENCY FOR ROUTERS
# =====================================================

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
