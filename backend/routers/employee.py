from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.models.employee import Employee

router = APIRouter(prefix="/workforce", tags=["Workforce Planning"])


# =====================================================
# GET EMPLOYEES (WITH FILTERS)
# =====================================================

@router.get("/employees")
def get_employees(
    team: str | None = None,
    region: str | None = None,
    status: str | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Employee)

    if team:
        query = query.filter(Employee.team == team)

    if region:
        query = query.filter(Employee.region == region)

    if status:
        query = query.filter(Employee.status == status)

    return query.all()


# =====================================================
# ADD EMPLOYEE
# =====================================================

@router.post("/employees")
def add_employee(
    name: str,
    role: str,
    designation: str | None = None,
    team: str | None = None,
    region: str | None = None,
    manager_id: int | None = None,
    db: Session = Depends(get_db)
):
    new_employee = Employee(
        name=name,
        role=role,
        designation=designation,
        team=team,
        region=region,
        manager_id=manager_id,
        status="active"
    )

    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)

    return {
        "message": "Employee added successfully",
        "employee_id": new_employee.id
    }


# =====================================================
# UPDATE EMPLOYEE (SAFE VERSION)
# =====================================================

@router.put("/employees/{employee_id}")
def update_employee(
    employee_id: int,
    name: str | None = None,
    role: str | None = None,
    designation: str | None = None,
    team: str | None = None,
    region: str | None = None,
    manager_id: int | None = None,
    status: str | None = None,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    # 🔒 Only allow safe fields to update
    if name is not None:
        employee.name = name

    if role is not None:
        employee.role = role

    if designation is not None:
        employee.designation = designation

    if team is not None:
        employee.team = team

    if region is not None:
        employee.region = region

    if manager_id is not None:
        try:
            employee.manager_id = int(manager_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="manager_id must be integer")

    if status is not None:
        employee.status = status

    db.commit()
    db.refresh(employee)

    return {"message": "Employee updated successfully"}


# =====================================================
# DELETE EMPLOYEE
# =====================================================

@router.delete("/employees/{employee_id}")
def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    db.delete(employee)
    db.commit()

    return {"message": "Employee deleted successfully"}
