from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import date, timedelta
from typing import List

from .. import models, schemas
from ..database import get_db
from .auth_dependency import get_current_user

router = APIRouter(prefix="/habits", tags=["Habits"])

@router.get("/", response_model=List[schemas.HabitOut])
def get_all_habits(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return db.query(models.Habit).filter(models.Habit.user_id == user.id).all()


@router.post("/", response_model=schemas.HabitOut)
def create_habit(
    habit_data: schemas.HabitCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    habit = models.Habit(user_id=user.id, name=habit_data.name, is_active=habit_data.is_active)
    db.add(habit)
    db.commit()
    db.refresh(habit)
    return habit


@router.get("/weekly", response_model=List[schemas.HabitWeekView])
def get_weekly_habits(
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    today = date.today()
    # Get Monday of current week
    start_week = today - timedelta(days=today.weekday())
    end_week = start_week + timedelta(days=6)

    habits = (
        db.query(models.Habit)
        .filter(models.Habit.user_id == user.id, models.Habit.is_active == True)
        .all()
    )

    result = []
    for h in habits:
        logs = (
            db.query(models.HabitLog)
            .filter(models.HabitLog.habit_id == h.id,
                    models.HabitLog.date.between(start_week, end_week))
            .all()
        )

        # Initialize week data with proper day names matching frontend
        week_data = {
            "Mon": False,
            "Tue": False,
            "Wed": False,
            "Thu": False,
            "Fri": False,
            "Sat": False,
            "Sun": False
        }

        # Map logs to correct days using weekday index
        for log in logs:
            weekday_index = log.date.weekday()  # 0=Monday, 6=Sunday
            day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
            day_key = day_names[weekday_index]
            week_data[day_key] = log.is_completed

        result.append({
            "id": h.id,
            "name": h.name,
            "week": week_data
        })

    return result


@router.post("/mark")
def mark_habit(
    log_data: schemas.HabitLogCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    habit = db.query(models.Habit).filter(
        models.Habit.id == log_data.habit_id,
        models.Habit.user_id == user.id
    ).first()

    if not habit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Habit not found")

    log = db.query(models.HabitLog).filter(
        models.HabitLog.habit_id == log_data.habit_id,
        models.HabitLog.date == log_data.date
    ).first()

    if not log:
        log = models.HabitLog(
            habit_id=log_data.habit_id,
            date=log_data.date,
            is_completed=log_data.is_completed
        )
        db.add(log)
    else:
        log.is_completed = log_data.is_completed

    db.commit()
    return {"message": "Habit status updated successfully"}


@router.delete("/{habit_id}")
def delete_habit(
    habit_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    habit = db.query(models.Habit).filter(
        models.Habit.id == habit_id,
        models.Habit.user_id == user.id
    ).first()

    if not habit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Habit not found")

    db.delete(habit)
    db.commit()
    return {"message": "Habit deleted successfully"}


@router.get("/analytics", response_model=schemas.HabitAnalyticsOut)
def get_habit_analytics(
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    today = date.today()
    week_start = today - timedelta(days=today.weekday())

    habits = db.query(models.Habit).filter(models.Habit.user_id == user.id).all()
    total_habits = len(habits)

    completed_today = (
        db.query(models.HabitLog)
        .join(models.Habit)
        .filter(
            models.Habit.user_id == user.id,
            models.HabitLog.date == today,
            models.HabitLog.is_completed == True
        ).count()
    )

    week_logs = (
        db.query(models.HabitLog)
        .join(models.Habit)
        .filter(
            models.Habit.user_id == user.id,
            models.HabitLog.date >= week_start,
            models.HabitLog.date <= week_start + timedelta(days=6)
        ).all()
    )

    total_week = len(week_logs)
    completed_week = sum(1 for l in week_logs if l.is_completed)
    weekly_completion_rate = (completed_week / total_week) * 100 if total_week > 0 else 0

    # Simple streak calculation
    streaks = {}
    for h in habits:
        logs = (
            db.query(models.HabitLog)
            .filter(models.HabitLog.habit_id == h.id)
            .order_by(models.HabitLog.date.desc())
            .limit(7)
            .all()
        )
        current_streak = 0
        for log in logs:
            if log.is_completed:
                current_streak += 1
            else:
                break
        streaks[h.name] = current_streak

    return schemas.HabitAnalyticsOut(
        total_habits=total_habits,
        completed_today=completed_today,
        weekly_completion_rate=weekly_completion_rate,
        streaks=streaks
    )