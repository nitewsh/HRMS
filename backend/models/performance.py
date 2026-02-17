from sqlalchemy import Column, Integer, String, Float, DateTime
from backend.core.database import Base
from datetime import datetime


class PerformanceReview(Base):
    __tablename__ = "performance_reviews"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(String, nullable=False)
    reviewer_id = Column(String, nullable=False)

    rating = Column(Float, nullable=False)
    comment = Column(String, nullable=True)
    review_cycle = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)