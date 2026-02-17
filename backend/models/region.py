from sqlalchemy import Column, Integer, String, ForeignKey
from backend.core.database import Base



class Region(Base):
    __tablename__ = "regions"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    parent_id = Column(Integer, ForeignKey("regions.id"), nullable=True)