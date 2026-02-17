from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional
from datetime import datetime

from backend.core.database import get_db
from backend.db import AuditLog

router = APIRouter(prefix="/governance", tags=["Governance"])


# =====================================================
# 1️⃣ SIMPLE AUDIT LOG LIST (FRONTEND SAFE)
# =====================================================
@router.get("/audit-logs")
def get_audit_logs(
    actor_id: Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    entity: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(AuditLog)

    # Filtering
    if actor_id:
        query = query.filter(AuditLog.actor_id == actor_id)

    if action:
        query = query.filter(AuditLog.action == action)

    if entity:
        query = query.filter(AuditLog.entity == entity)

    if start_date:
        try:
            start = datetime.fromisoformat(start_date)
            query = query.filter(AuditLog.timestamp >= start)
        except:
            pass

    if end_date:
        try:
            end = datetime.fromisoformat(end_date)
            query = query.filter(AuditLog.timestamp <= end)
        except:
            pass

    logs = query.order_by(desc(AuditLog.timestamp)).all()

    # 🔥 IMPORTANT: Return ARRAY (not object)
    return [
        {
            "id": l.id,
            "actor_id": l.actor_id,
            "action": l.action,
            "entity": l.entity,
            "entity_id": l.entity_id,
            "timestamp": l.timestamp
        }
        for l in logs
    ]


# =====================================================
# 2️⃣ GOVERNANCE SUMMARY (KPI CARDS)
# =====================================================
@router.get("/summary")
def governance_summary(db: Session = Depends(get_db)):

    total_logs = db.query(func.count(AuditLog.id)).scalar() or 0

    unique_actors = (
        db.query(func.count(func.distinct(AuditLog.actor_id))).scalar()
        or 0
    )

    unique_actions = (
        db.query(func.count(func.distinct(AuditLog.action))).scalar()
        or 0
    )

    return {
        "total_audit_logs": total_logs,
        "unique_actors": unique_actors,
        "unique_actions": unique_actions
    }


# =====================================================
# 3️⃣ ACTION DISTRIBUTION (BAR CHART)
# =====================================================
@router.get("/action-distribution")
def action_distribution(db: Session = Depends(get_db)):

    results = (
        db.query(AuditLog.action, func.count(AuditLog.id))
        .group_by(AuditLog.action)
        .all()
    )

    return [
        {"action": action, "count": count}
        for action, count in results
    ]


# =====================================================
# 4️⃣ ACTOR DISTRIBUTION (TOP ACTORS)
# =====================================================
@router.get("/actor-distribution")
def actor_distribution(db: Session = Depends(get_db)):

    results = (
        db.query(AuditLog.actor_id, func.count(AuditLog.id))
        .group_by(AuditLog.actor_id)
        .all()
    )

    return [
        {"actor": actor, "count": count}
        for actor, count in results
    ]


# =====================================================
# 5️⃣ RECENT ACTIVITY (FOR DASHBOARD WIDGET)
# =====================================================
@router.get("/recent")
def recent_activity(limit: int = 10, db: Session = Depends(get_db)):

    logs = (
        db.query(AuditLog)
        .order_by(desc(AuditLog.timestamp))
        .limit(limit)
        .all()
    )

    return [
        {
            "id": l.id,
            "actor_id": l.actor_id,
            "action": l.action,
            "entity": l.entity,
            "entity_id": l.entity_id,
            "timestamp": l.timestamp
        }
        for l in logs
    ]
