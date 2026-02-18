from sqlalchemy import Column, Integer, String, DateTime
from backend.core.database import Base
from datetime import datetime


class HiringPosition(Base):
    __tablename__ = "hiring_positions"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(200), nullable=False)
    department = Column(String(150))
    status = Column(String(50), default="open")

    openings = Column(Integer, default=1)
    filled = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)
