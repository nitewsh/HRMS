from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from ..db import get_db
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
    avg_rating = db.query(func.avg(PerformanceReview.rating)).scalar() or 0
    total_reviews = db.query(func.count(PerformanceReview.id)).scalar() or 0

    # ---------------- Attrition ----------------
    high_risk = db.query(func.count(AttritionSignal.id)).filter(
        AttritionSignal.risk_level == "High"
    ).scalar() or 0

    attrition_risk_percent = (
        (high_risk / total_headcount) * 100
        if total_headcount else 0
    )

    # ---------------- Payroll ----------------
    payroll_query = db.query(func.sum(PayrollRecord.paid_amount))

    if month:
        payroll_query = payroll_query.filter(PayrollRecord.month == month)

    total_payroll = payroll_query.scalar() or 0

    cost_per_head = (
        total_payroll / active_employees
        if active_employees else 0
    )

    # ---------------- Attendance ----------------
    total_attendance = db.query(func.count(AttendanceRecord.id)).scalar() or 0

    absent_count = db.query(func.count(AttendanceRecord.id)).filter(
        AttendanceRecord.status == "Absent"
    ).scalar() or 0

    absenteeism_rate = (
        (absent_count / total_attendance) * 100
        if total_attendance else 0
    )

    # ---------------- Hiring ----------------
    open_positions = db.query(func.count(HiringPosition.id)).filter(
        HiringPosition.status == "Open"
    ).scalar() or 0

    total_pipeline = db.query(
        func.sum(HiringPosition.candidates_in_pipeline)
    ).scalar() or 0

    # ---------------- Governance ----------------
    total_audit_logs = db.query(func.count(AuditLog.id)).scalar() or 0

    # =================================================
    return {
        "workforce": {
            "total_headcount": total_headcount,
            "active_employees": active_employees,
            "inactive_employees": inactive_employees
        },
        "performance": {
            "average_rating": round(avg_rating, 2),
            "total_reviews": total_reviews
        },
        "attrition": {
            "high_risk_employees": high_risk,
            "attrition_risk_percent": round(attrition_risk_percent, 2)
        },
        "payroll": {
            "total_payroll": round(total_payroll, 2),
            "cost_per_head": round(cost_per_head, 2)
        },
        "attendance": {
            "absenteeism_rate": round(absenteeism_rate, 2)
        },
        "hiring": {
            "open_positions": open_positions,
            "candidates_in_pipeline": total_pipeline
        },
        "governance": {
            "total_audit_events": total_audit_logs
        }
    }


# =====================================================
# 2️⃣ HEADCOUNT BY REGION (CHART READY)
# =====================================================

@router.get("/headcount-by-region")
def headcount_by_region(db: Session = Depends(get_db)):

    results = (
        db.query(
            Employee.region,
            func.count(Employee.id)
        )
        .group_by(Employee.region)
        .all()
    )

    return [
        {"region": region, "count": count}
        for region, count in results
    ]


# =====================================================
# 3️⃣ ATTRITION TREND (MONTHLY) — FIXED
# =====================================================

@router.get("/attrition-trend")
def attrition_trend(db: Session = Depends(get_db)):

    results = (
        db.query(
            func.substr(AttritionSignal.computed_at, 1, 7).label("month"),
            func.count(AttritionSignal.id)
        )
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

    # High attrition alert
    high_risk = db.query(func.count(AttritionSignal.id)).filter(
        AttritionSignal.risk_level == "High"
    ).scalar() or 0

    if high_risk > 5:
        alerts.append({
            "type": "Attrition",
            "severity": "High",
            "message": f"{high_risk} employees at high attrition risk"
        })

    # High absenteeism alert
    total_attendance = db.query(func.count(AttendanceRecord.id)).scalar() or 0
    absent = db.query(func.count(AttendanceRecord.id)).filter(
        AttendanceRecord.status == "Absent"
    ).scalar() or 0

    absenteeism_rate = (
        (absent / total_attendance) * 100
        if total_attendance else 0
    )

    if absenteeism_rate > 8:
        alerts.append({
            "type": "Attendance",
            "severity": "Medium",
            "message": f"Absenteeism rate is {round(absenteeism_rate, 2)}%"
        })

    # Governance spike alert
    audit_logs = db.query(func.count(AuditLog.id)).scalar() or 0

    if audit_logs > 100:
        alerts.append({
            "type": "Governance",
            "severity": "Medium",
            "message": "High audit activity detected"
        })

    return alerts
