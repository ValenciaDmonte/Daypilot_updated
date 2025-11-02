#settings.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models
from ..database import get_db

router = APIRouter(prefix="/settings", tags=["Settings"])


# -------------------- FETCH SETTINGS --------------------
@router.get("/{user_id}")
def get_user_settings(user_id: int, db: Session = Depends(get_db)):
    settings = db.query(models.UserSettings).filter_by(user_id=user_id).first()

    if not settings:
        # Create default if not found (useful for first-time users)
        settings = models.UserSettings(user_id=user_id)
        db.add(settings)
        db.commit()
        db.refresh(settings)

    return {
        "user_id": settings.user_id,
        "timetable_notifications": settings.timetable_notifications,
        "habit_notifications": settings.habit_notifications,
        "daily_email_report": settings.daily_email_report,
        "daily_email_time": settings.daily_email_time.strftime("%H:%M") if settings.daily_email_time else None,
        "habit_reminder_time": settings.habit_reminder_time.strftime("%H:%M") if settings.habit_reminder_time else None
    }


# -------------------- UPDATE SETTINGS --------------------
@router.put("/{user_id}")
def update_user_settings(user_id: int, data: dict, db: Session = Depends(get_db)):
    settings = db.query(models.UserSettings).filter_by(user_id=user_id).first()
    if not settings:
        raise HTTPException(status_code=404, detail="Settings not found")

    for key, value in data.items():
        if hasattr(settings, key):
            if key in ["daily_email_time", "habit_reminder_time"] and isinstance(value, str):
                from datetime import datetime
                value = datetime.strptime(value, "%H:%M").time()
            setattr(settings, key, value)

    db.commit()
    db.refresh(settings)
    from ..routers.reminders import reschedule_user_jobs

    # Reapply schedule dynamically when settings change
    reschedule_user_jobs(
     user_id,
     settings.daily_email_time,
     settings.habit_reminder_time
    )
    


    return {"message": "Settings updated successfully", "settings": data}
