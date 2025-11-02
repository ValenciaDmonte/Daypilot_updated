# backend/routers/adjustment_routes.py

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date
from ..database import get_db
from .. import models
from .auth_dependency import get_current_user
from ..models import User

router = APIRouter(prefix="/adjustments", tags=["Adjustments"])

def format_time(t):
    if t is None:
        return ""
    if isinstance(t, str):
        return t[:5]  # trim seconds
    return t.strftime("%H:%M")

@router.get("/combined-today")
def get_combined_today(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    today_str = date.today().strftime("%A")
    tasks = db.query(models.Timetable).filter(
        models.Timetable.user_id == current_user.id,
        models.Timetable.day == today_str
    ).all()

    combined = []
    for t in tasks:
        adj = db.query(models.DailyAdjustment).filter(
            models.DailyAdjustment.user_id == current_user.id,
            models.DailyAdjustment.subject.ilike(f"%{t.subject}%"),
            models.DailyAdjustment.date == date.today()
        ).first()

        reason = adj.reason if adj else ""
        # If rescheduled, append new time
        if adj and getattr(adj, "new_time", None):
            reason += f" (Rescheduled to {adj.new_time})"

        combined.append({
            "subject": t.subject,
            "start_time": format_time(t.start_time),
            "end_time": format_time(t.end_time),
            "reason": reason
        })

    return {"tasks": combined}
