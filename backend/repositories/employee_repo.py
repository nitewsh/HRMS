from sqlalchemy.orm import Session
from backend.models.employee import Employee


def get_all_employees(db: Session):
    return db.query(Employee).all()


def get_employee_by_id(db: Session, emp_id: str):
    return db.query(Employee).filter(Employee.employee_id == emp_id).first()


def create_employee(db: Session, data):
    employee = Employee(**data)
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee