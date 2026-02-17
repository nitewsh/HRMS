from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.services.employee_service import fetch_all_employees

router = APIRouter(prefix="/employees", tags=["Employees"])


@router.get("/")
def get_employees(db: Session = Depends(get_db)):
    return fetch_all_employees(db)