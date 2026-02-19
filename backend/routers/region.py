from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db import get_db
from models.region import Region

router = APIRouter(prefix="/regions")

@router.get("/")
def get_regions(db: Session = Depends(get_db)):
    regions = db.query(Region).all()
    return regions