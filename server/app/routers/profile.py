from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import crud, schemas
from ..database import get_db

router = APIRouter(prefix="/profile", tags=["profile"])

@router.get("/", response_model=schemas.ProfileResponse)
def get_profile(db: Session = Depends(get_db)):
    return crud.get_profile(db)

@router.put("/", response_model=schemas.ProfileResponse)
def update_profile(profile_update: schemas.ProfileUpdate, db: Session = Depends(get_db)):
    return crud.update_profile(db, profile_update=profile_update)