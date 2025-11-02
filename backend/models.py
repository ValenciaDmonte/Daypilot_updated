#models.py
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey,Date,Time,Boolean
from .database import Base
from datetime import date, datetime, time
from sqlalchemy.orm import relationship
from datetime import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    role = Column(String, nullable=False)
    dob = Column(Date, nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    last_login = Column(DateTime, default=datetime.now,nullable=True)

    timetables = relationship("Timetable", back_populates="owner")
    # General app settings (privacy, DND, etc.)
    settings = relationship("Settings", back_populates="user", uselist=False)
    # Notification & schedule preferences
    user_settings = relationship("UserSettings", back_populates="user", uselist=False)
    # In User model
    habits = relationship("Habit", back_populates="user", cascade="all, delete-orphan")
    daily_adjustments = relationship("DailyAdjustment", back_populates="user", cascade="all, delete-orphan")
    push_subscriptions = relationship(
    "PushSubscription", back_populates="user", cascade="all, delete-orphan"
    )


class Timetable(Base):
    __tablename__ = "timetables"

    id = Column(Integer, primary_key=True, index=True)
    subject = Column(String, nullable=False)
    day = Column(String, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))

    owner = relationship("User", back_populates="timetables")

class DailyAdjustment(Base):
    __tablename__ = "daily_adjustments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    subject = Column(String, nullable=False)
    reason = Column(String, nullable=False)
    suggestion = Column(String, nullable=False)
    date = Column(Date, default=datetime.now().date())
    created_at = Column(DateTime, default=datetime.now)

    user = relationship("User", back_populates="daily_adjustments")


class Settings(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)

   

    # 🔒 Privacy
    profile_visibility = Column(String, default="public")  # public/private
    privacy_mode = Column(Boolean, default=False)          # replaces twoFactorEnabled

    # 🔔 Notifications
    email_notifications = Column(Boolean, default=True)
    push_notifications = Column(Boolean, default=False)
    dnd_start = Column(String, default="22:00")
    dnd_end = Column(String, default="07:00")

    user = relationship("User", back_populates="settings")


class Habit(Base):
    __tablename__ = "habits"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    created_at = Column(Date, default=date.today)
    is_active = Column(Boolean, default=True)

    logs = relationship("HabitLog", back_populates="habit", cascade="all, delete-orphan")
    user = relationship("User", back_populates="habits")

class HabitLog(Base):
    __tablename__ = "habit_logs"

    id = Column(Integer, primary_key=True, index=True)
    habit_id = Column(Integer, ForeignKey("habits.id"), nullable=False)
    date = Column(Date, nullable=False)
    is_completed = Column(Boolean, default=False)

    habit = relationship("Habit", back_populates="logs")


class ReminderLog(Base):
    __tablename__ = "reminder_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    type = Column(String, nullable=False)  # 'habit' or 'schedule'
    title = Column(String, nullable=False)
    message = Column(String, nullable=False)
    date = Column(Date, default=date.today)
    sent_at = Column(DateTime, default=datetime.now)

class PushSubscription(Base):
    __tablename__ = "push_subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    endpoint = Column(String, unique=True, nullable=False)
    p256dh = Column(String, nullable=False)
    auth = Column(String, nullable=False)

    # Establish relationship with User
    user = relationship("User", back_populates="push_subscriptions")

class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True)

    # Notification toggles
    timetable_notifications = Column(Boolean, default=True)
    habit_notifications = Column(Boolean, default=True)
    daily_email_report = Column(Boolean, default=True)

    # Time preferences
    daily_email_time = Column(Time, default=time(21, 30))  # 9:30 PM
    habit_reminder_time = Column(Time, default=time(8, 0))  # 8:00 AM

    user = relationship("User", back_populates="user_settings")
