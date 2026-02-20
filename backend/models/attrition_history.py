from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from db import Base


class AttritionHistory(Base):
    __tablename__ = "attrition_history"

    id = Column(Integer, primary_key=True, index=True)
    month = Column(String, nullable=False, index=True)
    high_risk_count = Column(Integer, default=0)
    medium_risk_count = Column(Integer, default=0)
    low_risk_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)