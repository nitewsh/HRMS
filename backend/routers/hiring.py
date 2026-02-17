from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from ..db import get_db
from backend.db import HiringPosition, AuditLog
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/hiring", tags=["Hiring"])


# =====================================================
# 1️⃣ FULL POSITION TABLE (SPREADSHEET READY)
# =====================================================
@router.get("/positions")
def get_positions(
    status: Optional[str] = Query(None),
    department: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    page: int = 1,
    page_size: int = 50,
    db: Session = Depends(get_db)
):
    query = db.query(HiringPosition)

    if status:
        query = query.filter(HiringPosition.status == status)

    if department:
        query = query.filter(HiringPosition.department == department)

    if role:
        query = query.filter(HiringPosition.role == role)

    total_records = query.count()

    positions = (
        query.order_by(desc(HiringPosition.created_at))
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return {
        "total_records": total_records,
        "page": page,
        "page_size": page_size,
        "data": [
            {
                "id": p.id,
                "role": p.role,
                "department": p.department,
                "status": p.status,
                "candidates_in_pipeline": p.candidates_in_pipeline,
                "offers_released": p.offers_released,
                "created_at": p.created_at
            }
            for p in positions
        ]
    }


# =====================================================
# 2️⃣ CREATE NEW POSITION
# =====================================================
@router.post("/create")
def create_position(
    role: str,
    department: str,
    db: Session = Depends(get_db)
):
    position = HiringPosition(
        role=role,
        department=department,
        status="Open",
        candidates_in_pipeline=0,
        offers_released=0,
        created_at=datetime.utcnow()
    )

    db.add(position)
    db.commit()
    db.refresh(position)

    # Governance Log
    db.add(AuditLog(
        actor_id=0,
        action="CREATE_POSITION",
        entity="HiringPosition",
        entity_id=position.id
    ))
    db.commit()

    return {"message": "Position created", "position_id": position.id}


# =====================================================
# 3️⃣ UPDATE POSITION PIPELINE
# =====================================================
@router.put("/update/{position_id}")
def update_position(
    position_id: int,
    status: Optional[str] = None,
    candidates_in_pipeline: Optional[int] = None,
    offers_released: Optional[int] = None,
    db: Session = Depends(get_db)
):
    position = db.query(HiringPosition).filter(
        HiringPosition.id == position_id
    ).first()

    if not position:
        raise HTTPException(status_code=404, detail="Position not found")

    if status:
        position.status = status

    if candidates_in_pipeline is not None:
        position.candidates_in_pipeline = candidates_in_pipeline

    if offers_released is not None:
        position.offers_released = offers_released

    db.commit()

    db.add(AuditLog(
        actor_id=0,
        action="UPDATE_POSITION",
        entity="HiringPosition",
        entity_id=position.id
    ))
    db.commit()

    return {"message": "Position updated"}


# =====================================================
# 4️⃣ HIRING SUMMARY (KPI READY)
# =====================================================
@router.get("/summary")
def hiring_summary(db: Session = Depends(get_db)):

    open_positions = db.query(func.count(HiringPosition.id)).filter(
        HiringPosition.status == "Open"
    ).scalar()

    closed_positions = db.query(func.count(HiringPosition.id)).filter(
        HiringPosition.status == "Closed"
    ).scalar()

    total_pipeline = db.query(func.sum(HiringPosition.candidates_in_pipeline)).scalar() or 0

    total_offers = db.query(func.sum(HiringPosition.offers_released)).scalar() or 0

    return {
        "open_positions": open_positions,
        "closed_positions": closed_positions,
        "candidates_in_pipeline": total_pipeline,
        "offers_released": total_offers
    }


# =====================================================
# 5️⃣ STATUS DISTRIBUTION (FOR CHARTS)
# =====================================================
@router.get("/status-distribution")
def status_distribution(db: Session = Depends(get_db)):

    results = (
        db.query(HiringPosition.status, func.count(HiringPosition.id))
        .group_by(HiringPosition.status)
        .all()
    )

    return [
        {"status": status, "count": count}
        for status, count in results
    ]


# =====================================================
# 6️⃣ DEPARTMENT WISE OPENINGS
# =====================================================
@router.get("/department-distribution")
def department_distribution(db: Session = Depends(get_db)):

    results = (
        db.query(HiringPosition.department, func.count(HiringPosition.id))
        .group_by(HiringPosition.department)
        .all()
    )

    return [
        {"department": dept, "count": count}
        for dept, count in results
    ]


# =====================================================
# 7️⃣ PIPELINE HEALTH SCORE
# =====================================================
@router.get("/pipeline-health")
def pipeline_health(db: Session = Depends(get_db)):

    positions = db.query(HiringPosition).all()

    health_data = []

    for p in positions:
        ratio = (
            p.offers_released / p.candidates_in_pipeline
            if p.candidates_in_pipeline > 0 else 0
        )

        health_data.append({
            "position_id": p.id,
            "role": p.role,
            "conversion_ratio": round(ratio, 2)
        })

    return health_data
