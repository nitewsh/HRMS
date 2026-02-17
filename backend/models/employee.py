from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from backend.core.database import Base

class Employee(Base):
    __tablename__ = "employees"

    # ✅ PRIMARY KEY (THIS WAS MISSING)
    id = Column(Integer, primary_key=True, index=True)

    region_id = Column(Integer, ForeignKey("regions.id"), nullable=True)

    employee_id = Column(String, unique=True, index=True)
    name = Column(String)
    department = Column(String)
    region = Column(String)

    salary = Column(Float)
    status = Column(String)