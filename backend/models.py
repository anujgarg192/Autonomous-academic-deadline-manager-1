from datetime import datetime, date

from database import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    available_hours = db.Column(db.Float, default=6.0, nullable=False)

    tasks = db.relationship("Task", backref="user", lazy=True, cascade="all, delete-orphan")
    schedule_blocks = db.relationship("ScheduleBlock", backref="user", lazy=True, cascade="all, delete-orphan")
    analytics_rows = db.relationship("Analytics", backref="user", lazy=True, cascade="all, delete-orphan")


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False)
    deadline = db.Column(db.DateTime, nullable=False, index=True)
    estimated_hours = db.Column(db.Float, nullable=False)
    priority_type = db.Column(db.String(32), nullable=False)
    difficulty = db.Column(db.String(32), nullable=False)
    status = db.Column(db.String(32), default="pending", nullable=False, index=True)
    priority_score = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class ScheduleBlock(db.Model):
    __tablename__ = "schedule_blocks"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    task_id = db.Column(db.Integer, db.ForeignKey("tasks.id"), nullable=False, index=True)
    scheduled_date = db.Column(db.Date, nullable=False, index=True)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    is_simulation = db.Column(db.Boolean, default=False, nullable=False)

    task = db.relationship("Task")


class Analytics(db.Model):
    __tablename__ = "analytics"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    date = db.Column(db.Date, default=date.today, nullable=False, index=True)
    tasks_completed = db.Column(db.Integer, default=0, nullable=False)
    tasks_missed = db.Column(db.Integer, default=0, nullable=False)
    hours_scheduled = db.Column(db.Float, default=0.0, nullable=False)
    hours_completed = db.Column(db.Float, default=0.0, nullable=False)


class DailyBriefingCache(db.Model):
    __tablename__ = "daily_briefing_cache"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False, index=True)
    briefing_text = db.Column(db.Text, nullable=False)
