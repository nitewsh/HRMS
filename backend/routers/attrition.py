from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from typing import Optional

from ..db import get_db
from backend.db import (
    Employee,
    PerformanceReview,
    AttendanceRecord,
)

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

    return {
        "employee_id": employee.id,
        "employee_name": employee.name,
        "team": employee.team,
        "region": employee.region,
        "risk_level": risk_level,
        "drivers": drivers,
        "avg_rating": round(avg_rating, 2),
        "absenteeism_rate": round(absenteeism_rate, 2)
    }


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
        risk_data = calculate_employee_risk(db, emp)

        if risk_level and risk_data["risk_level"] != risk_level:
            continue

        results.append(risk_data)

    return results


# =====================================================
# 2️⃣ RISK DISTRIBUTION (TRUE DISTRIBUTION)
# =====================================================

@router.get("/distribution")
def risk_distribution(db: Session = Depends(get_db)):

    employees = db.query(Employee).all()

    distribution = {"Low": 0, "Medium": 0, "High": 0}

    for emp in employees:
        risk_data = calculate_employee_risk(db, emp)
        distribution[risk_data["risk_level"]] += 1

    return distribution


# =====================================================
# 3️⃣ RISK BY TEAM (HIGH RISK ONLY)
# =====================================================

@router.get("/by-team")
def risk_by_team(db: Session = Depends(get_db)):

    employees = db.query(Employee).all()
    team_data = {}

    for emp in employees:
        risk_data = calculate_employee_risk(db, emp)

        if risk_data["risk_level"] == "High":
            team_data[emp.team] = team_data.get(emp.team, 0) + 1

    return [
        {"team": team, "high_risk_count": count}
        for team, count in team_data.items()
    ]


# =====================================================
# 4️⃣ RISK DRIVERS ANALYSIS
# =====================================================

@router.get("/drivers")
def risk_drivers(db: Session = Depends(get_db)):

    employees = db.query(Employee).all()
    driver_count = {}

    for emp in employees:
        risk_data = calculate_employee_risk(db, emp)

        for driver in risk_data["drivers"]:
            driver_count[driver] = driver_count.get(driver, 0) + 1

    return [
        {"driver": driver, "count": count}
        for driver, count in driver_count.items()
    ]


# =====================================================
# 5️⃣ ATTRITION SUMMARY (LIVE KPI)
# =====================================================

@router.get("/summary")
def attrition_summary(db: Session = Depends(get_db)):

    employees = db.query(Employee).all()

    total_headcount = len(employees)

    distribution = {"Low": 0, "Medium": 0, "High": 0}

    for emp in employees:
        risk_data = calculate_employee_risk(db, emp)
        distribution[risk_data["risk_level"]] += 1

    high_risk_percent = (
        (distribution["High"] / total_headcount) * 100
        if total_headcount else 0
    )

    return {
        "total_headcount": total_headcount,
        "high_risk": distribution["High"],
        "medium_risk": distribution["Medium"],
        "low_risk": distribution["Low"],
        "high_risk_percent": round(high_risk_percent, 2)
    }
