from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from typing import Optional

from backend.core.database import get_db
from backend.db import PerformanceReview, Employee

router = APIRouter(
    prefix="/performance",
    tags=["Performance"]
)

# =====================================================
# 1️⃣ ADD REVIEW
# =====================================================

@router.post("/review")
def add_review(
    employee_id: int,
    reviewer_id: int,
    rating: float,
    comment: Optional[str] = "",
    review_cycle: Optional[str] = "2025-Q1",
    db: Session = Depends(get_db)
):
    # Validate employee
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    review = PerformanceReview(
        employee_id=employee_id,
        reviewer_id=reviewer_id,
        rating=rating,
        comment=comment,
        review_cycle=review_cycle,
        created_at=datetime.utcnow()
    )

    db.add(review)
    db.commit()
    db.refresh(review)

    return {
        "message": "Review added successfully",
        "review_id": review.id
    }


# =====================================================
# 2️⃣ GET REVIEWS (FILTERABLE TABLE)
# =====================================================

@router.get("/reviews")
def get_reviews(
    employee_id: Optional[int] = Query(None),
    review_cycle: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(PerformanceReview)

    if employee_id:
        query = query.filter(PerformanceReview.employee_id == employee_id)

    if review_cycle:
        query = query.filter(PerformanceReview.review_cycle == review_cycle)

    reviews = query.order_by(PerformanceReview.created_at.desc()).all()

    return [
        {
            "id": r.id,
            "employee_id": r.employee_id,
            "reviewer_id": r.reviewer_id,
            "rating": r.rating,
            "comment": r.comment,
            "review_cycle": r.review_cycle,
            "created_at": r.created_at
        }
        for r in reviews
    ]


# =====================================================
# 3️⃣ RATING DISTRIBUTION (FOR BAR CHART)
# =====================================================

@router.get("/distribution")
def rating_distribution(db: Session = Depends(get_db)):

    results = (
        db.query(
            PerformanceReview.rating,
            func.count(PerformanceReview.id)
        )
        .group_by(PerformanceReview.rating)
        .all()
    )

    distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}

    for rating, count in results:
        if rating is not None:
            key = int(round(rating))
            if key in distribution:
                distribution[key] = count

    return distribution


# =====================================================
# 4️⃣ AVERAGE RATING PER EMPLOYEE
# =====================================================

@router.get("/average-by-employee")
def avg_rating_by_employee(db: Session = Depends(get_db)):

    results = (
        db.query(
            PerformanceReview.employee_id,
            func.avg(PerformanceReview.rating)
        )
        .group_by(PerformanceReview.employee_id)
        .all()
    )

    return [
        {
            "employee_id": emp_id,
            "average_rating": round(avg or 0, 2)
        }
        for emp_id, avg in results
    ]


# =====================================================
# 5️⃣ TOP PERFORMERS
# =====================================================

@router.get("/top-performers")
def top_performers(limit: int = 5, db: Session = Depends(get_db)):

    results = (
        db.query(
            PerformanceReview.employee_id,
            func.avg(PerformanceReview.rating).label("avg_rating")
        )
        .group_by(PerformanceReview.employee_id)
        .order_by(func.avg(PerformanceReview.rating).desc())
        .limit(limit)
        .all()
    )

    return [
        {
            "employee_id": emp_id,
            "average_rating": round(avg_rating or 0, 2)
        }
        for emp_id, avg_rating in results
    ]


# =====================================================
# 6️⃣ LOW PERFORMERS (RISK DETECTION)
# =====================================================

@router.get("/low-performers")
def low_performers(
    threshold: float = 2.5,
    db: Session = Depends(get_db)
):

    results = (
        db.query(
            PerformanceReview.employee_id,
            func.avg(PerformanceReview.rating).label("avg_rating")
        )
        .group_by(PerformanceReview.employee_id)
        .having(func.avg(PerformanceReview.rating) <= threshold)
        .all()
    )

    return [
        {
            "employee_id": emp_id,
            "average_rating": round(avg_rating or 0, 2)
        }
        for emp_id, avg_rating in results
    ]


# =====================================================
# 7️⃣ PERFORMANCE SUMMARY KPI
# =====================================================

@router.get("/summary")
def performance_summary(db: Session = Depends(get_db)):

    total_reviews = db.query(func.count(PerformanceReview.id)).scalar() or 0

    avg_rating = db.query(func.avg(PerformanceReview.rating)).scalar() or 0

    employees_reviewed = (
        db.query(func.count(func.distinct(PerformanceReview.employee_id)))
        .scalar()
        or 0
    )

    return {
        "total_reviews": total_reviews,
        "average_rating": round(avg_rating, 2),
        "employees_reviewed": employees_reviewed
    }
