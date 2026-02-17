from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.core.database import Base



class Scenario(Base):
    __tablename__ = "scenarios"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)

    # Workforce changes
    hire_increase_pct = Column(Float, default=0.0)
    attrition_reduction_pct = Column(Float, default=0.0)

    # Performance uplift
    performance_boost_pct = Column(Float, default=0.0)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    attrition_signals = relationship(
        "AttritionSignal",
        back_populates="scenario",
        cascade="all, delete-orphan"
    )


class AttritionSignal(Base):
    __tablename__ = "attrition_signals"

    id = Column(Integer, primary_key=True, index=True)

    scenario_id = Column(Integer, ForeignKey("scenarios.id"), nullable=False)

    department = Column(String, nullable=False)
    risk_score = Column(Float, default=0.0)
    projected_attrition = Column(Float, default=0.0)

    created_at = Column(DateTime, default=datetime.utcnow)

    scenario = relationship("Scenario", back_populates="attrition_signals")
