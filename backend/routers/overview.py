from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from backend.core.database import get_db
from backend.db import (
    Employee,
    PerformanceReview,
    AttritionSignal,
    PayrollRecord,
    AttendanceRecord,
    HiringPosition,
    AuditLog
)

router = APIRouter(prefix="/overview", tags=["Executive Overview"])


# =====================================================
# 1️⃣ MASTER EXECUTIVE DASHBOARD
# =====================================================

@router.get("/dashboard")
def executive_dashboard(
    month: Optional[str] = Query(None, description="Format: YYYY-MM"),
    db: Session = Depends(get_db)
):

    # ---------------- Workforce ----------------
    total_headcount = db.query(func.count(Employee.id)).scalar() or 0

    active_employees = db.query(func.count(Employee.id)).filter(
        Employee.status == "active"
    ).scalar() or 0

    inactive_employees = total_headcount - active_employees

    # ---------------- Performance ----------------
    avg_rating = db.query(func.avg(PerformanceReview.rating)).scalar()
    avg_rating = round(avg_rating, 2) if avg_rating else 0

    total_reviews = db.query(func.count(PerformanceReview.id)).scalar() or 0

    # ---------------- Attrition ----------------
    high_risk = db.query(func.count(AttritionSignal.id)).filter(
        AttritionSignal.risk_score >= 0.7
    ).scalar() or 0

    attrition_risk_percent = round(
        (high_risk / total_headcount) * 100, 2
    ) if total_headcount else 0

    # ---------------- Payroll ----------------
    payroll_query = db.query(func.sum(PayrollRecord.total_compensation))

    if month:
        payroll_query = payroll_query.filter(
            func.strftime("%Y-%m", PayrollRecord.recorded_at) == month
        )

    total_payroll = payroll_query.scalar() or 0

    cost_per_head = round(
        total_payroll / active_employees, 2
    ) if active_employees else 0

    # ---------------- Attendance ----------------
    total_attendance = db.query(func.count(AttendanceRecord.id)).scalar() or 0

    absent_count = db.query(func.count(AttendanceRecord.id)).filter(
        func.lower(AttendanceRecord.status) == "absent"
    ).scalar() or 0

    absenteeism_rate = round(
        (absent_count / total_attendance) * 100, 2
    ) if total_attendance else 0

    # ---------------- Hiring ----------------
    open_positions = db.query(func.count(HiringPosition.id)).filter(
        func.lower(HiringPosition.status) == "open"
    ).scalar() or 0

    total_openings = db.query(
        func.sum(HiringPosition.openings)
    ).scalar() or 0

    # ---------------- Governance ----------------
    total_audit_logs = db.query(func.count(AuditLog.id)).scalar() or 0

    return {
        "workforce": {
            "total_headcount": total_headcount,
            "active_employees": active_employees,
            "inactive_employees": inactive_employees
        },
        "performance": {
            "average_rating": avg_rating,
            "total_reviews": total_reviews
        },
        "attrition": {
            "high_risk_employees": high_risk,
            "attrition_risk_percent": attrition_risk_percent
        },
        "payroll": {
            "total_payroll": round(total_payroll, 2),
            "cost_per_head": cost_per_head
        },
        "attendance": {
            "absenteeism_rate": absenteeism_rate
        },
        "hiring": {
            "open_positions": open_positions,
            "total_openings": total_openings
        },
        "governance": {
            "total_audit_events": total_audit_logs
        }
    }


# =====================================================
# 2️⃣ HEADCOUNT BY REGION (FIXED NULL ISSUE)
# =====================================================

@router.get("/headcount-by-region")
def headcount_by_region(db: Session = Depends(get_db)):

    results = (
        db.query(
            func.coalesce(Employee.region, "Unknown").label("region"),
            func.count(Employee.id)
        )
        .group_by("region")
        .all()
    )

    return [
        {"region": region, "count": count}
        for region, count in results
    ]


# =====================================================
# 3️⃣ ATTRITION TREND (MONTHLY)
# =====================================================

@router.get("/attrition-trend")
def attrition_trend(db: Session = Depends(get_db)):

    results = (
        db.query(
            func.strftime("%Y-%m", AttritionSignal.created_at).label("month"),
            func.count(AttritionSignal.id)
        )
        .filter(AttritionSignal.risk_score >= 0.7)
        .group_by("month")
        .order_by("month")
        .all()
    )

    return [
        {"month": month, "high_risk_count": count}
        for month, count in results
    ]


# =====================================================
# 4️⃣ EXECUTIVE ALERTS
# =====================================================

@router.get("/alerts")
def executive_alerts(db: Session = Depends(get_db)):

    alerts = []

    # Attrition Alert
    high_risk = db.query(func.count(AttritionSignal.id)).filter(
        AttritionSignal.risk_score >= 0.7
    ).scalar() or 0

    if high_risk > 5:
        alerts.append({
            "type": "Attrition",
            "severity": "High",
            "message": f"{high_risk} employees at high attrition risk"
        })

    # Attendance Alert
    total_attendance = db.query(func.count(AttendanceRecord.id)).scalar() or 0
    absent = db.query(func.count(AttendanceRecord.id)).filter(
        func.lower(AttendanceRecord.status) == "absent"
    ).scalar() or 0

    absenteeism_rate = (
        (absent / total_attendance) * 100
    ) if total_attendance else 0

    if absenteeism_rate > 8:
        alerts.append({
            "type": "Attendance",
            "severity": "Medium",
            "message": f"Absenteeism rate is {round(absenteeism_rate, 2)}%"
        })

    # Governance Alert
    audit_logs = db.query(func.count(AuditLog.id)).scalar() or 0

    if audit_logs > 100:
        alerts.append({
            "type": "Governance",
            "severity": "Medium",
            "message": "High audit activity detected"
        })

    return alerts
