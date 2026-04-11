from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import crud, schemas
from ..database import get_db

router = APIRouter(prefix="/stats", tags=["stats"])

@router.get("/overview", response_model=schemas.StatsResponse)
def get_overview_stats(db: Session = Depends(get_db)):
    return crud.get_stats(db)

@router.get("/eisenhower", response_model=schemas.EisenhowerStats)
def get_eisenhower_stats(db: Session = Depends(get_db)):
    return crud.get_eisenhower_stats(db)

@router.get("/size135", response_model=schemas.Size135Stats)
def get_size135_stats(db: Session = Depends(get_db)):
    return crud.get_size135_stats(db)