from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.db import get_db
from backend.models.scenario import Scenario
from backend.services.scenario_engine import compute_projection

router = APIRouter(prefix="/scenario")


@router.post("/create")
def create_scenario(
    name: str,
    hire_increase_pct: float = 0,
    attrition_reduction_pct: float = 0,
    performance_boost_pct: float = 0,
    db: Session = Depends(get_db)
):
    scenario = Scenario(
        name=name,
        hire_increase_pct=hire_increase_pct,
        attrition_reduction_pct=attrition_reduction_pct,
        performance_boost_pct=performance_boost_pct
    )
    db.add(scenario)
    db.commit()
    db.refresh(scenario)

    return scenario


@router.get("/run/{scenario_id}")
def run_scenario(scenario_id: int, db: Session = Depends(get_db)):
    scenario = db.query(Scenario).get(scenario_id)
    return compute_projection(db, scenario)


@router.get("/all")
def list_scenarios(db: Session = Depends(get_db)):
    return db.query(Scenario).all()