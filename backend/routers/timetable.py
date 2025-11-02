#timetable.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Timetable,User
from .auth_dependency import get_current_user
from ..schemas import TimetableCreate, TimetableOut
from typing import List

router = APIRouter(prefix="/timetable", tags=["Timetable"])

@router.post("/add-task", response_model=TimetableOut)
def create_entry(entry: TimetableCreate, current_user: User = Depends(get_current_user),db: Session = Depends(get_db)):
    new_entry = Timetable(**entry.dict(), user_id=current_user.id)  # replace with logged-in user id
    db.add(new_entry)
    db.commit()
    db.refresh(new_entry)
    return new_entry


@router.get("/get-timetable", response_model=List[TimetableOut])
def get_all(db: Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    return db.query(Timetable).filter(Timetable.user_id==current_user.id).all()

@router.get("/{today}", response_model=List[TimetableOut])
def get_all(today: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    
    return (
        db.query(Timetable)
        .filter(
            (Timetable.user_id == current_user.id) & (Timetable.day == today)
        )
        .all()
    )


@router.put("/edit-task/{id}")
def update_entry(id: int, entry: TimetableCreate, db: Session = Depends(get_db),):
    record = db.query(Timetable).filter(Timetable.id == id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Not found")
    for key, value in entry.dict().items():
        setattr(record, key, value)
    db.commit()
    return {"message": "Updated successfully"}

@router.delete("/{id}")
def delete_entry(id: int, db: Session = Depends(get_db)):
    record = db.query(Timetable).filter(Timetable.id == id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Not found")
    db.delete(record)
    db.commit()
    return {"message": "Deleted successfully"}
