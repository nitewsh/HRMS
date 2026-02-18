from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.core.database import get_db
from backend.db import Task, AuditLog
from datetime import datetime

router = APIRouter(
    prefix="/tasks",
    tags=["HR Task Management"]
)

# =====================================================
# 1️⃣ CREATE TASK
# =====================================================

@router.post("/create")
def create_task(
    employee_id: int,
    manager_id: int,
    description: str,
    db: Session = Depends(get_db)
):
    task = Task(
        employee_id=employee_id,
        manager_id=manager_id,
        description=description,
        status="assigned",
        created_at=datetime.utcnow()
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    db.add(AuditLog(
        actor_id=manager_id,
        action="CREATE_TASK",
        entity="Task",
        entity_id=task.id,
        timestamp=datetime.utcnow()
    ))
    db.commit()

    return {
        "message": "Task created successfully",
        "task_id": task.id
    }


# =====================================================
# 2️⃣ GET ALL TASKS (ADMIN VIEW)
# =====================================================

@router.get("/all")
def get_all_tasks(db: Session = Depends(get_db)):

    tasks = db.query(Task).order_by(Task.created_at.desc()).all()

    return [
        {
            "id": t.id,
            "employee_id": t.employee_id,
            "manager_id": t.manager_id,
            "description": t.description,
            "status": t.status,
            "employee_comment": t.employee_comment,
            "manager_comment": t.manager_comment,
            "rating": t.rating,
            "created_at": t.created_at
        }
        for t in tasks
    ]


# =====================================================
# 3️⃣ GET TASKS FOR MANAGER
# =====================================================

@router.get("/manager/{manager_id}")
def get_manager_tasks(manager_id: int, db: Session = Depends(get_db)):

    tasks = db.query(Task).filter(Task.manager_id == manager_id).all()

    return [
        {
            "id": t.id,
            "employee_id": t.employee_id,
            "description": t.description,
            "status": t.status,
            "employee_comment": t.employee_comment,   # ✅ now visible
            "manager_comment": t.manager_comment,
            "rating": t.rating,
            "created_at": t.created_at
        }
        for t in tasks
    ]


# =====================================================
# 4️⃣ GET TASKS FOR EMPLOYEE  ✅ FIXED
# =====================================================

@router.get("/employee/{employee_id}")
def get_employee_tasks(employee_id: int, db: Session = Depends(get_db)):

    tasks = db.query(Task).filter(Task.employee_id == employee_id).all()

    return [
        {
            "id": t.id,
            "manager_id": t.manager_id,
            "description": t.description,
            "status": t.status,
            "employee_comment": t.employee_comment,
            "manager_comment": t.manager_comment,   # 🔥 FIXED
            "rating": t.rating,
            "created_at": t.created_at
        }
        for t in tasks
    ]


# =====================================================
# 5️⃣ EMPLOYEE COMMENT
# =====================================================

@router.put("/employee-comment/{task_id}")
def employee_comment(
    task_id: int,
    comment: str,
    db: Session = Depends(get_db)
):

    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if task.status == "reviewed":
        raise HTTPException(status_code=400, detail="Task already reviewed")

    task.employee_comment = comment
    task.status = "employee_updated"

    db.commit()

    db.add(AuditLog(
        actor_id=task.employee_id,
        action="EMPLOYEE_COMMENT",
        entity="Task",
        entity_id=task.id,
        timestamp=datetime.utcnow()
    ))
    db.commit()

    return {"message": "Employee comment added successfully"}


# =====================================================
# 6️⃣ MANAGER REVIEW
# =====================================================

@router.put("/manager-review/{task_id}")
def manager_review(
    task_id: int,
    rating: int,
    comment: str,
    db: Session = Depends(get_db)
):

    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if task.status == "reviewed":
        raise HTTPException(status_code=400, detail="Task already reviewed")

    if rating < 1 or rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")

    task.rating = rating
    task.manager_comment = comment
    task.status = "reviewed"

    db.commit()

    db.add(AuditLog(
        actor_id=task.manager_id,
        action="MANAGER_REVIEW",
        entity="Task",
        entity_id=task.id,
        timestamp=datetime.utcnow()
    ))
    db.commit()

    return {"message": "Manager review completed successfully"}


# =====================================================
# 7️⃣ TASK SUMMARY KPI
# =====================================================

@router.get("/summary")
def task_summary(db: Session = Depends(get_db)):

    total = db.query(func.count(Task.id)).scalar() or 0

    assigned = db.query(func.count(Task.id)).filter(Task.status == "assigned").scalar() or 0

    employee_updated = db.query(func.count(Task.id)).filter(Task.status == "employee_updated").scalar() or 0

    reviewed = db.query(func.count(Task.id)).filter(Task.status == "reviewed").scalar() or 0

    return {
        "total_tasks": total,
        "assigned_tasks": assigned,
        "employee_updated_tasks": employee_updated,
        "reviewed_tasks": reviewed
    }
