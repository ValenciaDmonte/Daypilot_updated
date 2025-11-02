#chatbot.py
import os
import json
from datetime import datetime, date
from sqlalchemy.orm import Session
from dotenv import load_dotenv
from groq import Groq
from redis import Redis
from . import models

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Redis for chat memory
redis_client = Redis(host='localhost', port=6379, db=0, decode_responses=True)

# ------------------ REDIS HELPERS ------------------
def get_session_history(user_id: int, session_id: str):
    key = f"chat:{user_id}:{session_id}"
    history_json = redis_client.get(key)
    if history_json:
        return json.loads(history_json)
    return []

def save_session_history(user_id: int, session_id: str, history: list):
    key = f"chat:{user_id}:{session_id}"
    redis_client.setex(key, 86400, json.dumps(history))


# ------------------ CHATBOT CORE ------------------
def process_chat_message(db: Session, user_id: int, message: str, session_id: str = None):
    if not session_id:
        session_id = "default"

    chat_history = get_session_history(user_id, session_id)
    if not chat_history:
        chat_history.append({
            "role": "assistant",
            "content": "Hi! I’m DayPilot, your smart academic assistant. 💡 How can I help you today?"
        })

    # ---------- Fetch today’s schedule ----------
    today_str = date.today().strftime("%A")
    todays_tasks = db.query(models.Timetable).filter(
        models.Timetable.user_id == user_id,
        models.Timetable.day == today_str
    ).all()
    todays_adjustments = db.query(models.DailyAdjustment).filter(
        models.DailyAdjustment.user_id == user_id,
        models.DailyAdjustment.date == date.today()
    ).all()

    schedule_summary = ""
    for t in todays_tasks:
        adj = next((a for a in todays_adjustments if t.subject.lower() in a.subject.lower()), None)
        if adj:
            schedule_summary += f"- {t.subject} ({t.start_time}-{t.end_time}) - {adj.reason}\n"
        else:
            schedule_summary += f"- {t.subject} ({t.start_time}-{t.end_time})\n"
    if not schedule_summary:
        schedule_summary = "No tasks scheduled for today."

    # ---------- User habits ----------
    user_habits = db.query(models.Habit).filter(models.Habit.user_id == user_id).all()
    habit_summary = ", ".join([h.name for h in user_habits]) if user_habits else "No habits set."

    # ---------- System prompt ----------
    system_prompt = f"""
    You are DayPilot, a smart academic assistant.

    Today's schedule:
    {schedule_summary}

    User habits:
    {habit_summary}

    You can:
    1. Answer normal questions (like ChatGPT).
    2. Manage schedule: detect cancel/reschedule, and edit if reason/time changes.
    3. Give reminders about habits.
    """

    messages = [{"role": "system", "content": system_prompt}] + chat_history + [{"role": "user", "content": message}]

    # ---------- AI reply ----------
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages
    )
    reply = response.choices[0].message.content.strip()

    # ---------- Check if message relates to schedule ----------
    classification = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": "Classify the message as one of: 'cancel', 'reschedule', 'edit', or 'other'."
            },
            {"role": "user", "content": message}
        ]
    )
    message_type = classification.choices[0].message.content.lower().strip()

    # ---------- Handle schedule adjustments ----------
    if message_type in ["cancel", "reschedule", "edit"]:
        try:
            task_analysis = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Extract subject, old_time, new_time, and reason from the user's message. "
                            "Respond in JSON like: "
                            '{"subject": "WPC", "old_time": "10-12", "new_time": "3-5", "reason": "faculty meeting"}'
                        )
                    },
                    {"role": "user", "content": message}
                ]
            )
            info = json.loads(task_analysis.choices[0].message.content)
        except Exception:
            info = {}

        subject = info.get("subject", "Unknown Subject")
        old_time = info.get("old_time")
        new_time = info.get("new_time")
        reason = info.get("reason", "Schedule adjustment")

        # Check if DailyAdjustment exists for this subject today
        adjustment = db.query(models.DailyAdjustment).filter(
            models.DailyAdjustment.user_id == user_id,
            models.DailyAdjustment.subject == subject,
            models.DailyAdjustment.date == date.today()
        ).first()

        if adjustment:
            # Update existing record
            if message_type == "cancel":
                adjustment.reason = f"{reason} (Cancelled)"
            elif message_type == "reschedule":
                adjustment.reason = f"{reason} (Rescheduled to {new_time})" if new_time else reason
            elif message_type == "edit":
                adjustment.reason = reason
            adjustment.suggestion = reply
            adjustment.created_at = datetime.now()
        else:
            # Create new record
            reason_text = reason
            if message_type == "cancel":
                reason_text += " (Cancelled)"
            elif message_type == "reschedule" and new_time:
                reason_text += f" (Rescheduled to {new_time})"

            adjustment = models.DailyAdjustment(
                user_id=user_id,
                subject=subject,
                reason=reason_text,
                suggestion=reply,
                date=date.today(),
                created_at=datetime.now()
            )
            db.add(adjustment)
        db.commit()

    # ---------- Save history ----------
    chat_history.append({"role": "user", "content": message})
    chat_history.append({"role": "assistant", "content": reply})
    save_session_history(user_id, session_id, chat_history)

    return {"reply": reply, "session_id": session_id}
