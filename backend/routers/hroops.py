from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from backend.core.database import get_db
from backend.db import AttendanceRecord, Employee, AuditLog
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/hrops", tags=["HR Operations"])

# =====================================================
# 1️⃣ FULL ATTENDANCE TABLE (FRONTEND SAFE ARRAY)
# =====================================================

@router.get("/attendance")
def get_attendance(
    employee_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(AttendanceRecord)

    if employee_id:
        query = query.filter(AttendanceRecord.employee_id == employee_id)

    if status:
        query = query.filter(AttendanceRecord.status == status)

    if start_date:
        try:
            start = datetime.fromisoformat(start_date)
            query = query.filter(AttendanceRecord.date >= start)
        except:
            pass

    if end_date:
        try:
            end = datetime.fromisoformat(end_date)
            query = query.filter(AttendanceRecord.date <= end)
        except:
            pass

    records = query.order_by(AttendanceRecord.date.desc()).all()

    return [
        {
            "id": r.id,
            "employee_id": r.employee_id,
            "date": r.date,
            "status": r.status,
            "hours_worked": r.hours_worked,
            "created_at": r.created_at
        }
        for r in records
    ]


# =====================================================
# 2️⃣ MARK ATTENDANCE
# =====================================================

@router.post("/mark-attendance")
def mark_attendance(
    employee_id: int,
    date: str,
    status: str,
    hours_worked: float = 0,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    try:
        attendance_date = datetime.fromisoformat(date)
    except:
        raise HTTPException(status_code=400, detail="Invalid date format. Use ISO format.")

    record = AttendanceRecord(
        employee_id=employee_id,
        date=attendance_date,
        status=status,
        hours_worked=hours_worked,
        created_at=datetime.utcnow()
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    # Audit Log
    audit = AuditLog(
        actor_id=employee_id,
        action="MARK_ATTENDANCE",
        entity="AttendanceRecord",
        entity_id=record.id,
        timestamp=datetime.utcnow()
    )

    db.add(audit)
    db.commit()

    return {
        "message": "Attendance recorded successfully",
        "record_id": record.id
    }


# =====================================================
# 3️⃣ ABSENTEEISM KPI
# =====================================================

@router.get("/absenteeism-rate")
def absenteeism_rate(db: Session = Depends(get_db)):

    total = db.query(func.count(AttendanceRecord.id)).scalar() or 0

    absent = db.query(func.count(AttendanceRecord.id)).filter(
        AttendanceRecord.status == "Absent"
    ).scalar() or 0

    rate = (absent / total * 100) if total else 0

    return {
        "absenteeism_rate": round(rate, 2)
    }


# =====================================================
# 4️⃣ STATUS DISTRIBUTION (FOR CHARTS)
# =====================================================

@router.get("/status-distribution")
def status_distribution(db: Session = Depends(get_db)):

    results = (
        db.query(
            AttendanceRecord.status,
            func.count(AttendanceRecord.id)
        )
        .group_by(AttendanceRecord.status)
        .all()
    )

    return [
        {"status": status, "count": count}
        for status, count in results
    ]


# =====================================================
# 5️⃣ AVERAGE HOURS KPI
# =====================================================

@router.get("/average-hours")
def average_hours(db: Session = Depends(get_db)):

    avg_hours = db.query(func.avg(AttendanceRecord.hours_worked)).scalar() or 0

    return {
        "average_hours_worked": round(avg_hours, 2)
    }


# =====================================================
# 6️⃣ TEAM-WISE ABSENTEEISM
# =====================================================

@router.get("/team-absenteeism")
def team_absenteeism(db: Session = Depends(get_db)):

    results = (
        db.query(
            Employee.team,
            func.count(AttendanceRecord.id).label("total"),
            func.sum(
                case(
                    (AttendanceRecord.status == "Absent", 1),
                    else_=0
                )
            ).label("absent")
        )
        .join(Employee, Employee.id == AttendanceRecord.employee_id)
        .group_by(Employee.team)
        .all()
    )

    data = []

    for team, total, absent in results:
        total = total or 0
        absent = absent or 0
        rate = (absent / total * 100) if total else 0

        data.append({
            "team": team,
            "absenteeism_rate": round(rate, 2)
        })

    return data


# =====================================================
# 7️⃣ MONTHLY ATTENDANCE TREND
# =====================================================

@router.get("/monthly-trend")
def monthly_trend(db: Session = Depends(get_db)):

    results = (
        db.query(
            func.strftime("%Y-%m", AttendanceRecord.date).label("month"),
            func.count(AttendanceRecord.id)
        )
        .group_by("month")
        .order_by("month")
        .all()
    )

    return [
        {"month": month, "records": count}
        for month, count in results
    ]
