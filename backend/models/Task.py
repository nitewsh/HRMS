from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from backend.core.database import Base
from datetime import datetime


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)

    # ================= FOREIGN KEYS =================
    employee_id = Column(
        Integer,
        ForeignKey("employees.id", ondelete="CASCADE"),
        index=True
    )

    manager_id = Column(Integer, index=True)

    # ================= TASK INFO =================
    description = Column(String(500))
    status = Column(String(50), default="pending")

    employee_comment = Column(String(500))
    manager_comment = Column(String(500))
    rating = Column(Integer)

    created_at = Column(DateTime, default=datetime.utcnow)

    # ================= RELATIONSHIP =================
    employee = relationship(
        "Employee",
        back_populates="tasks"
    )
