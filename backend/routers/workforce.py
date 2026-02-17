from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime

from ..db import get_db
from backend.db import Employee, AuditLog

router = APIRouter(prefix="/workforce", tags=["Workforce"])


# =====================================================
# 🔵 HELPER: CREATE AUDIT LOG
# =====================================================

def create_audit_log(db: Session, actor_id: str, action: str, entity: str, entity_id: int):
    log = AuditLog(
        actor_id=actor_id,
        action=action,
        entity=entity,
        entity_id=entity_id,
        timestamp=datetime.utcnow()
    )
    db.add(log)
    db.commit()


# =====================================================
# 1️⃣ FULL EMPLOYEE LIST
# =====================================================

@router.get("/employees")
def get_employees(
    team: str = Query(None),
    region: str = Query(None),
    status: str = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Employee)

    if team:
        query = query.filter(Employee.team == team)

    if region:
        query = query.filter(Employee.region == region)

    if status:
        query = query.filter(Employee.status == status)

    employees = query.all()

    return [
        {
            "id": e.id,
            "name": e.name,
            "role": e.role,
            "designation": e.designation,
            "team": e.team,
            "region": e.region,
            "manager_id": e.manager_id,
            "status": e.status,
            "joining_date": e.joining_date
        }
        for e in employees
    ]


# =====================================================
# 2️⃣ ADD EMPLOYEE + AUDIT
# =====================================================

@router.post("/add")
def add_employee(
    name: str,
    role: str,
    designation: str,
    team: str,
    region: str,
    manager_id: int = None,
    db: Session = Depends(get_db)
):
    employee = Employee(
        name=name,
        role=role,
        designation=designation,
        team=team,
        region=region,
        manager_id=manager_id,
        status="active"
    )

    db.add(employee)
    db.commit()
    db.refresh(employee)

    # 🔥 Audit log
    create_audit_log(
        db,
        actor_id="HR_ADMIN",
        action="ADD_EMPLOYEE",
        entity="Employee",
        entity_id=employee.id
    )

    return {"message": "Employee added", "employee_id": employee.id}


# =====================================================
# 3️⃣ UPDATE EMPLOYEE + AUDIT
# =====================================================

@router.put("/update/{employee_id}")
def update_employee(
    employee_id: int,
    name: str = None,
    designation: str = None,
    team: str = None,
    region: str = None,
    status: str = None,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    if name:
        employee.name = name
    if designation:
        employee.designation = designation
    if team:
        employee.team = team
    if region:
        employee.region = region
    if status:
        employee.status = status

    db.commit()

    # 🔥 Audit log
    create_audit_log(
        db,
        actor_id="HR_ADMIN",
        action="UPDATE_EMPLOYEE",
        entity="Employee",
        entity_id=employee.id
    )

    return {"message": "Employee updated"}


# =====================================================
# 4️⃣ HEADCOUNT BY TEAM
# =====================================================

@router.get("/headcount-by-team")
def headcount_by_team(db: Session = Depends(get_db)):

    results = (
        db.query(Employee.team, func.count(Employee.id))
        .group_by(Employee.team)
        .all()
    )

    return [
        {"team": team, "count": count}
        for team, count in results
    ]


# =====================================================
# 5️⃣ WORKFORCE SUMMARY
# =====================================================

@router.get("/summary")
def workforce_summary(db: Session = Depends(get_db)):

    total = db.query(func.count(Employee.id)).scalar()
    active = db.query(func.count(Employee.id)).filter(Employee.status == "active").scalar()
    inactive = db.query(func.count(Employee.id)).filter(Employee.status != "active").scalar()

    return {
        "total_headcount": total,
        "active_employees": active,
        "inactive_employees": inactive
    }
