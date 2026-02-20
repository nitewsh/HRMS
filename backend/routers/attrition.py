from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from typing import Optional

from db import get_db
from db import (
    Employee,
    PerformanceReview,
    AttendanceRecord,
)

# ✅ NEW IMPORT
from models.attrition_history import AttritionHistory

router = APIRouter(prefix="/attrition", tags=["Attrition Risk Analytics"])


# =====================================================
# 🔥 INTERNAL RISK ENGINE (DYNAMIC CALCULATION)
# =====================================================

def calculate_employee_risk(db: Session, employee: Employee):

    # -------- PERFORMANCE FACTOR --------
    avg_rating = db.query(
        func.avg(PerformanceReview.rating)
    ).filter(
        PerformanceReview.employee_id == employee.id
    ).scalar()

    avg_rating = float(avg_rating) if avg_rating else 3.0

    # -------- ATTENDANCE FACTOR --------
    total_attendance = db.query(
        func.count(AttendanceRecord.id)
    ).filter(
        AttendanceRecord.employee_id == employee.id
    ).scalar()

    absent_days = db.query(
        func.count(AttendanceRecord.id)
    ).filter(
        AttendanceRecord.employee_id == employee.id,
        AttendanceRecord.status == "Absent"
    ).scalar()

    absenteeism_rate = (
        (absent_days / total_attendance) * 100
        if total_attendance else 0
    )

    # -------- RISK LOGIC --------
    risk_score = 0
    drivers = []

    if avg_rating < 2.5:
        risk_score += 2
        drivers.append("Low Performance")

    if absenteeism_rate > 20:
        risk_score += 2
        drivers.append("High Absenteeism")

    if avg_rating < 3.0:
        risk_score += 1

    # -------- FINAL RISK LEVEL --------
    if risk_score >= 3:
        risk_level = "High"
    elif risk_score == 2:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return risk_level


# =====================================================
# 🔥 SAVE MONTHLY SNAPSHOT (NEW)
# =====================================================

def save_monthly_snapshot(db: Session):

    current_month = datetime.now().strftime("%Y-%m")

    # ❗ Check if snapshot already exists for this month
    existing = db.query(AttritionHistory).filter(
        AttritionHistory.month == current_month
    ).first()

    if existing:
        return  # prevent duplicate monthly entries

    employees = db.query(Employee).all()

    distribution = {"Low": 0, "Medium": 0, "High": 0}

    for emp in employees:
        risk_level = calculate_employee_risk(db, emp)
        distribution[risk_level] += 1

    snapshot = AttritionHistory(
        month=current_month,
        high_risk_count=distribution["High"],
        medium_risk_count=distribution["Medium"],
        low_risk_count=distribution["Low"]
    )

    db.add(snapshot)
    db.commit()


# =====================================================
# 1️⃣ FULL RISK TABLE (REAL-TIME)
# =====================================================

@router.get("/signals")
def get_attrition_signals(
    team: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
    risk_level: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):

    employees_query = db.query(Employee)

    if team:
        employees_query = employees_query.filter(Employee.team == team)

    if region:
        employees_query = employees_query.filter(Employee.region == region)

    employees = employees_query.all()

    results = []

    for emp in employees:
        level = calculate_employee_risk(db, emp)

        if risk_level and level != risk_level:
            continue

        results.append({
            "employee_id": emp.id,
            "employee_name": emp.name,
            "team": emp.team,
            "region": emp.region,
            "risk_level": level
        })

    return results


# =====================================================
# 2️⃣ RISK DISTRIBUTION
# =====================================================

@router.get("/distribution")
def risk_distribution(db: Session = Depends(get_db)):

    employees = db.query(Employee).all()

    distribution = {"Low": 0, "Medium": 0, "High": 0}

    for emp in employees:
        level = calculate_employee_risk(db, emp)
        distribution[level] += 1

    return distribution


# =====================================================
# 3️⃣ ATTRITION SUMMARY (LIVE KPI)
# =====================================================

@router.get("/summary")
def attrition_summary(db: Session = Depends(get_db)):

    employees = db.query(Employee).all()

    total_headcount = len(employees)
    distribution = {"Low": 0, "Medium": 0, "High": 0}

    for emp in employees:
        level = calculate_employee_risk(db, emp)
        distribution[level] += 1

    high_risk_percent = (
        (distribution["High"] / total_headcount) * 100
        if total_headcount else 0
    )

    # ✅ SAVE SNAPSHOT EACH TIME SUMMARY IS CALLED
    save_monthly_snapshot(db)

    return {
        "total_headcount": total_headcount,
        "high_risk": distribution["High"],
        "medium_risk": distribution["Medium"],
        "low_risk": distribution["Low"],
        "high_risk_percent": round(high_risk_percent, 2)
    }


# =====================================================
# 4️⃣ ATTRITION TREND (NEW ENDPOINT)
# =====================================================

@router.get("/trend")
def attrition_trend(db: Session = Depends(get_db)):

    records = db.query(AttritionHistory).order_by(
        AttritionHistory.month
    ).all()

    return [
        {
            "month": r.month,
            "high": r.high_risk_count,
            "medium": r.medium_risk_count,
            "low": r.low_risk_count
        }
        for r in records
    ]