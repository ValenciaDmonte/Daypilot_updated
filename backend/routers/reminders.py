#reminder.py

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, date, time
from zoneinfo import ZoneInfo
from apscheduler.schedulers.background import BackgroundScheduler
import os
import multiprocessing
import platform
import json
from ..database import get_db, SessionLocal, engine
from ..utils.email_service import send_email
import asyncio
print("🔍 Connected DB URL:", str(engine.url))

print("🔍 Connected DB URL:", str(engine.url))
# Detect if we're in Uvicorn's main process (works on Windows too)
def is_main_process() -> bool:
    # On Windows, RUN_MAIN is not always set, so we fall back to process name
    return (
        os.getenv("RUN_MAIN") == "true"
        or multiprocessing.current_process().name == "MainProcess"
        or platform.system() == "Windows"
    )

from .. import models
from ..database import get_db, SessionLocal

IST = ZoneInfo("Asia/Kolkata")

router = APIRouter(prefix="/reminders", tags=["Reminders"])

# ---- APScheduler (guard against double-start on --reload) ----
import multiprocessing

# ---- APScheduler (guard against double-start on --reload) ----
scheduler = BackgroundScheduler(timezone=IST)

if not scheduler.running and is_main_process():
    scheduler.start()
    print("✅ APScheduler started in main process (detected cross-platform).")
    print(f"🕒 Scheduler active at: {datetime.now(IST).strftime('%Y-%m-%d %H:%M:%S %Z')}")
else:
    print("⚙️ Skipping duplicate scheduler in reloader process.")


# ------------------ UTILITIES ------------------

def _already_logged(db: Session, *, user_id: int, kind: str, title: str, for_date: date) -> bool:
    return db.query(models.ReminderLog).filter(
        models.ReminderLog.user_id == user_id,
        models.ReminderLog.type == kind,
        models.ReminderLog.title == title,
        models.ReminderLog.date == for_date
    ).first() is not None

def _log_reminder(db: Session, *, user_id: int, kind: str, title: str, message: str, for_date: date):
    db.add(models.ReminderLog(
        user_id=user_id, type=kind, title=title, message=message, date=for_date
    ))
    db.commit()

# Ensure a HabitLog row exists for today for each active habit (so we can track completion cleanly)
def _ensure_today_habit_logs(db: Session, *, user_id: int, today: date):
    habits = db.query(models.Habit).filter(
        models.Habit.user_id == user_id,
        models.Habit.is_active == True
    ).all()

    for h in habits:
        exists = db.query(models.HabitLog).filter(
            models.HabitLog.habit_id == h.id,
            models.HabitLog.date == today
        ).first()
        if not exists:
            db.add(models.HabitLog(habit_id=h.id, date=today, is_completed=False))
    db.commit()

# ------------------ TIMETABLE: 10-min reminders ------------------

def check_timetable_reminders():
    db = SessionLocal()
    try:
        now = datetime.now(IST)
        upcoming = now + timedelta(minutes=10)
        current_day = now.strftime("%A")

        tasks = db.query(models.Timetable).filter(models.Timetable.day == current_day).all()
        for task in tasks:
            # Combine today's date with the task's start time (assume local IST)
            task_dt = datetime.combine(now.date(), task.start_time).replace(tzinfo=IST)

            if now <= task_dt <= upcoming:
                # Avoid duplicate per subject per day
                if not _already_logged(db,
                                       user_id=task.user_id,
                                       kind="timetable",
                                       title=task.subject,
                                       for_date=now.date()):
                    msg = f"Upcoming class: {task.subject} starts at {task.start_time.strftime('%H:%M')}."
                    _log_reminder(db,
                                  user_id=task.user_id,
                                  kind="timetable",
                                  title=task.subject,
                                  message=msg,
                                  for_date=now.date())
                    print(f"🔔 [Timetable] {msg}")
                    # 🔔 Send browser push notification for upcoming class
                    # 🔔 Send browser push notification for upcoming class
                    send_webpush_notification(
                     user_id=task.user_id,
                     title="Upcoming Class ⏰",
                     body=f"{task.subject} starts at {task.start_time.strftime('%I:%M %p').lstrip('0')}!"
                    )


    finally:
        db.close()

# ------------------ HABITS: morning + 4-hour follow-ups ------------------

def morning_habit_kickoff():
    """12:46
     IST – One consolidated reminder listing all active habits for the day."""
    db = SessionLocal()
    try:
        today = datetime.now(IST).date()
        users = db.query(models.User).all()

        for user in users:
            # Ensure HabitLog rows exist for today (so later we can check completion)
            _ensure_today_habit_logs(db, user_id=user.id, today=today)

            active_habits = db.query(models.Habit).filter(
                models.Habit.user_id == user.id,
                models.Habit.is_active == True
            ).all()

            if not active_habits:
                continue

            # Avoid sending the morning kickoff twice
            if _already_logged(db, user_id=user.id, kind="habit_daily",
                               title="Daily Habit List", for_date=today):
                continue

            names = ", ".join(h.name for h in active_habits)
            msg = f"Good morning {user.full_name}! Your habits for today: {names}."
            _log_reminder(db, user_id=user.id, kind="habit_daily",
                          title="Daily Habit List", message=msg, for_date=today)
            print(f"🌅 [Habits] Sent morning list to {user.full_name}: {names}")
            # 🌅 Send push notification for morning habits
            send_webpush_notification(
            user_id=user.id,
            title="Morning Habits 🌅",
            body=f"Good morning {user.full_name}! Your habits for today: {names}."
            )


    finally:
        db.close()

def four_hour_followups():
    """12:00, 16:00, 20:00 IST – Remind only about habits not completed yet, once per window."""
    db = SessionLocal()
    try:
        now = datetime.now(IST)
        today = now.date()
        hour_key = now.strftime("%H")  # "12", "16", or "20"
        users = db.query(models.User).all()

        for user in users:
            # Avoid sending the same window twice per user
            already_window_sent = db.query(models.ReminderLog).filter(
                models.ReminderLog.user_id == user.id,
                models.ReminderLog.type == "habit_followup",
                models.ReminderLog.title == f"Habit Progress Check {hour_key}:00",
                models.ReminderLog.date == today
            ).first()

            if already_window_sent:
                continue

            # Incomplete habits = those with today's HabitLog == False
            incomplete = db.query(models.Habit).join(
                models.HabitLog, models.Habit.id == models.HabitLog.habit_id
            ).filter(
                models.Habit.user_id == user.id,
                models.Habit.is_active == True,
                models.HabitLog.date == today,
                models.HabitLog.is_completed == False
            ).all()

            if not incomplete:
                continue

            names = ", ".join(h.name for h in incomplete)
            title = f"Habit Progress Check {hour_key}:00"  # unique per window
            msg = f"You still need to complete: {names}."

            _log_reminder(
                db, user_id=user.id, kind="habit_followup",
                title=title, message=msg, for_date=today
            )
            print(f"⏰ [Habits {hour_key}:00] Follow-up to {user.full_name}: {names}")
            # ⏰ Send push for incomplete habits
            send_webpush_notification(
             user_id=user.id,
             title=f"Habit Progress Check {hour_key}:00 🔄",
             body=f"You still need to complete: {names}."
            )

    finally:
        db.close()

def send_daily_reports():
    """Send daily summary emails to all users."""
    db = SessionLocal()
    today = datetime.now(IST).date()

    # 💡 Motivational quotes pool
    quotes = [
        "Push yourself, because no one else is going to do it for you. 💪",
        "Every day may not be good, but there’s something good in every day. 🌤️",
        "Discipline is the bridge between goals and accomplishment. 🚀",
        "You don’t have to be extreme, just consistent. 🌱",
        "Small progress is still progress. Keep going! 🔥",
        "Your future is created by what you do today, not tomorrow. ✨",
        "Success is the sum of small efforts repeated day in and day out. 💫",
        "Stay positive, work hard, make it happen. 🌻"
    ]

    import random
    quote = random.choice(quotes)

    users = db.query(models.User).all()
    for user in users:
        # Timetable for today
        timetable = db.query(models.Timetable).filter(
            models.Timetable.user_id == user.id,
            models.Timetable.day == today.strftime("%A")
        ).all()

        # Habits completed and pending
        completed = db.query(models.Habit).join(models.HabitLog).filter(
            models.Habit.user_id == user.id,
            models.HabitLog.date == today,
            models.HabitLog.is_completed == True
        ).all()

        pending = db.query(models.Habit).join(models.HabitLog).filter(
            models.Habit.user_id == user.id,
            models.HabitLog.date == today,
            models.HabitLog.is_completed == False
        ).all()

        # Build HTML parts
        timetable_html = "".join(
            [f"<li>{t.subject} ({t.start_time.strftime('%I:%M %p')} – {t.end_time.strftime('%I:%M %p')})</li>"
             for t in timetable]
        ) or "<li>No classes today.</li>"

        completed_html = ", ".join(h.name for h in completed) or "None"
        pending_html = ", ".join(h.name for h in pending) or "None"

        # Email body (with motivation block 🧠✨)
        email_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; background-color:#f4f4f8; padding:20px;">
            <div style="max-width:600px; margin:auto; background:white; padding:20px; border-radius:10px;">
                <h2 style="color:#4A90E2;">🤖 Daypilot Daily Summary - {today.strftime('%b %d, %Y')}</h2>
                <p>Here’s your summary for today:</p>

                <h3>🕒 Timetable</h3>
                <ul>{timetable_html}</ul>

                <h3>✅ Habits Completed</h3>
                <p>{completed_html}</p>

                <h3>❌ Habits Pending</h3>
                <p>{pending_html}</p>

                <div style="margin-top:25px; background:#e6f7ff; padding:15px; border-left:5px solid #4A90E2; border-radius:6px;">
                    <h3 style="margin:0; color:#4A90E2;">💡 Today’s Motivation</h3>
                    <p style="font-style:italic; color:#333;">“{quote}”</p>
                </div>

                <p style="margin-top:20px; color:#777;">📅 See you tomorrow!</p>
            </div>
        </body>
        </html>
        """

        try:
            asyncio.run(send_email(
                subject=f"🌙 Daypilot Daily Summary - {today.strftime('%b %d, %Y')}",
                recipients=[user.email],
                body=email_body
            ))
            print(f"✅ Email sent to {user.email}")
        except Exception as e:
            print(f"❌ Failed to send email to {user.email}: {e}")

    db.close()


# ------------------ JOB SCHEDULES ------------------

# Timetable check every minute
if not any(j.id == "timetable_minutely" for j in scheduler.get_jobs()):
    scheduler.add_job(check_timetable_reminders, "interval", minutes=1,
                      id="timetable_minutely", coalesce=True, max_instances=1)

# Morning kickoff once per day  IST
if not any(j.id == "habits_morning" for j in scheduler.get_jobs()):
    scheduler.add_job(morning_habit_kickoff, "cron", hour=13, minute=33,
                      id="habits_morning", coalesce=True, max_instances=1)

# Four-hour followups at 12:00, 16:00, 20:00 IST
if not any(j.id == "habits_followups" for j in scheduler.get_jobs()):
    scheduler.add_job(four_hour_followups, "cron", hour="12,16,20", minute=0,
                      id="habits_followups", coalesce=True, max_instances=1)


# ------------------ INDIVIDUAL EMAIL & HABIT REMINDER JOBS ------------------

def send_daily_reports_for_user(user_id: int):
    """Send a daily summary email only for the given user."""
    db = SessionLocal()
    today = datetime.now(IST).date()

    quotes = [
        "Push yourself, because no one else is going to do it for you. 💪",
        "Every day may not be good, but there’s something good in every day. 🌤️",
        "Discipline is the bridge between goals and accomplishment. 🚀",
        "Small progress is still progress. Keep going! 🔥",
        "Success is the sum of small efforts repeated day in and day out. 💫",
    ]
    import random
    quote = random.choice(quotes)

    try:
        user = db.query(models.User).filter_by(id=user_id).first()
        settings = db.query(models.UserSettings).filter_by(user_id=user_id).first()
        if not user or not settings or not settings.daily_email_report:
            print(f"📭 Skipping daily email for user {user_id} (disabled or missing settings)")
            return

        # Fetch today's data
        timetable = db.query(models.Timetable).filter(
            models.Timetable.user_id == user.id,
            models.Timetable.day == today.strftime("%A")
        ).all()

        completed = db.query(models.Habit).join(models.HabitLog).filter(
            models.Habit.user_id == user.id,
            models.HabitLog.date == today,
            models.HabitLog.is_completed == True
        ).all()

        pending = db.query(models.Habit).join(models.HabitLog).filter(
            models.Habit.user_id == user.id,
            models.HabitLog.date == today,
            models.HabitLog.is_completed == False
        ).all()

        timetable_html = "".join(
            [f"<li>{t.subject} ({t.start_time.strftime('%I:%M %p')} – {t.end_time.strftime('%I:%M %p')})</li>"
             for t in timetable]
        ) or "<li>No classes today.</li>"

        completed_html = ", ".join(h.name for h in completed) or "None"
        pending_html = ", ".join(h.name for h in pending) or "None"

        email_body = f"""
        <html><body style="font-family:Arial;background:#f4f4f8;padding:20px;">
        <div style="max-width:600px;margin:auto;background:white;padding:20px;border-radius:10px;">
        <h2 style="color:#4A90E2;">🌙 Daypilot Daily Summary - {today.strftime('%b %d, %Y')}</h2>
        <p>Here’s your summary for today:</p>
        <h3>🕒 Timetable</h3><ul>{timetable_html}</ul>
        <h3>✅ Habits Completed</h3><p>{completed_html}</p>
        <h3>❌ Habits Pending</h3><p>{pending_html}</p>
        <div style="margin-top:25px;background:#e6f7ff;padding:15px;border-left:5px solid #4A90E2;">
        <h3 style="margin:0;color:#4A90E2;">💡 Today’s Motivation</h3>
        <p style="font-style:italic;">“{quote}”</p></div>
        <p style="margin-top:20px;color:#777;">📅 See you tomorrow!</p></div></body></html>
        """

        asyncio.run(send_email(
            subject=f"🌙 Daypilot Summary - {today.strftime('%b %d, %Y')}",
            recipients=[user.email],
            body=email_body
        ))
        print(f"✅ Sent daily email to {user.email}")

    except Exception as e:
        print(f"❌ Failed daily email for user {user_id}: {e}")
    finally:
        db.close()


def send_habit_reminder_for_user(user_id: int):
    """Send habit reminder only for this specific user."""
    db = SessionLocal()
    try:
        settings = db.query(models.UserSettings).filter_by(user_id=user_id).first()
        user = db.query(models.User).filter_by(id=user_id).first()
        if not settings or not settings.habit_notifications:
            print(f"🚫 Habit reminder disabled for user {user_id}")
            return

        send_webpush_notification(
            user_id=user_id,
            title="🌅 Morning Habits",
            body=f"Good morning {user.full_name}! Don’t forget your habits today."
        )
        print(f"✅ Sent habit reminder to {user.full_name}")
    finally:
        db.close()




# ------------------ ROUTES ------------------

@router.get("/")
def get_today_reminders(db: Session = Depends(get_db)):
    today = datetime.now(IST).date()
    rows = db.query(models.ReminderLog).filter(models.ReminderLog.date == today).order_by(models.ReminderLog.sent_at).all()
    return [
        {
            "id": r.id,
            "type": r.type,
            "title": r.title,
            "message": r.message,
            "date": r.date,
            "sent_at": r.sent_at
        } for r in rows
    ]

# Handy manual trigger for testing from the browser
@router.post("/_test/kickoff")
def test_kickoff():
    morning_habit_kickoff()
    return {"status": "ok"}

@router.post("/_test/followup")
def test_followup():
    four_hour_followups()
    return {"status": "ok"}

print("✅ Reminder scheduler initialized.")
for job in scheduler.get_jobs():
    print(f"📅 Scheduled job: {job.id} -> {job.trigger}")

# ==================== WEB PUSH NOTIFICATIONS ====================

from pywebpush import webpush, WebPushException
from dotenv import load_dotenv

load_dotenv()

VAPID_PRIVATE_KEY = os.getenv("VAPID_PRIVATE_KEY")
VAPID_PUBLIC_KEY = os.getenv("VAPID_PUBLIC_KEY")
VAPID_EMAIL = os.getenv("VAPID_EMAIL")

# Temporary in-memory store for subscriptions
SUBSCRIPTIONS = []

@router.get("/vapid-public-key")
def get_vapid_public_key():
    """Frontend calls this to get the public key for subscription"""
    return {"vapidPublicKey": VAPID_PUBLIC_KEY}


@router.post("/subscribe")
def subscribe_push(data: dict, db: Session = Depends(get_db)):
    """
    Frontend sends: { "user_id": 3, "subscription": { ... } }
    """
    user_id = data.get("user_id")
    subscription = data.get("subscription")

    if not subscription or not user_id:
        raise HTTPException(status_code=400, detail="Missing user_id or subscription data")

    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        raise HTTPException(status_code=400, detail="Invalid user_id type")

    endpoint = subscription["endpoint"]
    keys = subscription.get("keys", {})

    existing = db.query(models.PushSubscription).filter_by(endpoint=endpoint).first()

    try:
        if not existing:
            new_sub = models.PushSubscription(
                user_id=user_id,
                endpoint=endpoint,
                p256dh=keys.get("p256dh", ""),
                auth=keys.get("auth", "")
            )
            db.add(new_sub)
            db.flush()   # force SQL generation
            db.commit()  # commit transaction
            print(f"💾 Saved new subscription for user {user_id}: {endpoint[:50]}...")
        else:
            if existing.user_id is None:
                existing.user_id = user_id
                db.commit()
                print(f"🔁 Updated existing subscription with user_id={user_id}")
            else:
                print(f"✅ Subscription already exists for user {user_id}")

    except Exception as e:
        db.rollback()
        print(f"❌ Database commit failed: {e}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    finally:
        db.close()

    return {"status": "subscribed"}







def send_webpush_notification(user_id: int, title: str, body: str):
    """Send push notifications only to this user’s stored subscriptions"""
    db = SessionLocal()
    subs = db.query(models.PushSubscription).filter_by(user_id=user_id).all()
    print(f"🔍 Sending to {len(subs)} subscriptions for user {user_id}...")

    for sub in subs:
        try:
            webpush(
                subscription_info={
                    "endpoint": sub.endpoint,
                    "keys": {"p256dh": sub.p256dh, "auth": sub.auth},
                },
                data=json.dumps({"title": title, "body": body}),
                vapid_private_key=VAPID_PRIVATE_KEY,
                vapid_claims={"sub": VAPID_EMAIL},
            )
            print(f"📨 Sent push to user {user_id}")
        except WebPushException as ex:
            print(f"⚠️ Web push failed for user {user_id}: {ex}")
    db.close()



from apscheduler.triggers.cron import CronTrigger

def reschedule_user_jobs(user_id: int, daily_email_time: time, habit_reminder_time: time):
    """Schedule user-specific jobs for daily email and habit reminders."""
    email_job_id = f"daily_email_{user_id}"
    habit_job_id = f"habit_reminder_{user_id}"

    # Remove any previous jobs for this user
    for job_id in [email_job_id, habit_job_id]:
        job = scheduler.get_job(job_id)
        if job:
            scheduler.remove_job(job_id)
            print(f"🗑 Removed old job: {job_id}")

    db = SessionLocal()
    settings = db.query(models.UserSettings).filter_by(user_id=user_id).first()
    db.close()

    if not settings:
        print(f"⚠️ No settings found for user {user_id}")
        return

    # Schedule Daily Email (if enabled)
    if settings.daily_email_report:
        scheduler.add_job(
            func=send_daily_reports_for_user,
            trigger=CronTrigger(
                hour=daily_email_time.hour,
                minute=daily_email_time.minute,
                timezone=IST
            ),
            args=[user_id],
            id=email_job_id,
            replace_existing=True,
            coalesce=True,
            max_instances=1
        )
        print(f"📧 Rescheduled daily email for user {user_id} at {daily_email_time.strftime('%H:%M')}")
    else:
        print(f"🚫 Daily email disabled for user {user_id}")

    # Schedule Habit Reminder (if enabled)
    if settings.habit_notifications:
        scheduler.add_job(
            func=send_habit_reminder_for_user,
            trigger=CronTrigger(
                hour=habit_reminder_time.hour,
                minute=habit_reminder_time.minute,
                timezone=IST
            ),
            args=[user_id],
            id=habit_job_id,
            replace_existing=True,
            coalesce=True,
            max_instances=1
        )
        print(f"⏰ Rescheduled habit reminder for user {user_id} at {habit_reminder_time.strftime('%H:%M')}")
    else:
        print(f"🚫 Habit reminder disabled for user {user_id}")



@router.post("/_test/push/{user_id}")
def test_push(user_id: int):
    """Trigger a sample push notification manually for a specific user."""
    print(f"🚀 Triggering test push for user {user_id}...")
    send_webpush_notification(
        user_id,
        title="🚀 Web Push Test",
        body=f"Hi user {user_id}! Your web push setup works perfectly 🎉"
    )
    return {"status": "push_sent"}

@router.post("/_test/email")
def test_email_report():
    """Manually trigger the daily email summary for all users."""
    send_daily_reports()
    return {"status": "email_sent"}
from apscheduler.triggers.cron import CronTrigger

