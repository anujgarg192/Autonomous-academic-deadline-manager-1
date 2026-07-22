from functools import wraps

import bcrypt
from flask import Blueprint, jsonify, request, session

from config import DEFAULT_AVAILABLE_HOURS
from database import db
from datetime import datetime

from models import DailyBriefingCache, User
from scheduler.scheduler import replan_for_user

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def login_required(func):
    """Require a valid user session for protected routes."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Unauthorized"}), 401
        return func(*args, **kwargs)
    return wrapper


@auth_bp.post("/register")
def register():
    """Register a new user with bcrypt password hashing."""
    data = request.get_json() or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    available_hours = float(data.get("available_hours", DEFAULT_AVAILABLE_HOURS))

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400
    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Username already taken"}), 409

    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    user = User(username=username, password_hash=password_hash, available_hours=max(0.5, available_hours))
    db.session.add(user)
    db.session.commit()
    session["user_id"] = user.id
    replan_for_user(user)
    return jsonify({"message": "Registered successfully", "user": {"id": user.id, "username": user.username}})


@auth_bp.post("/login")
def login():
    """Authenticate a user and create Flask session."""
    data = request.get_json() or {}
    username = data.get("username")
    password = data.get("password", "")

    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({"error": "Username not found"}), 404
    if not bcrypt.checkpw(password.encode("utf-8"), user.password_hash.encode("utf-8")):
        return jsonify({"error": "Incorrect password"}), 401

    session["user_id"] = user.id
    return jsonify(
        {
            "message": "Logged in successfully",
            "user": {"id": user.id, "username": user.username, "available_hours": user.available_hours},
        }
    )


@auth_bp.post("/logout")
def logout():
    """Clear the current user session."""
    session.clear()
    return jsonify({"message": "Logged out"})


@auth_bp.get("/me")
@login_required
def me():
    """Return currently authenticated user info."""
    user = User.query.get(session["user_id"])
    return jsonify({"id": user.id, "username": user.username, "available_hours": user.available_hours})


@auth_bp.patch("/hours")
@login_required
def update_hours():
    """Update user available hours and trigger replanning."""
    user = User.query.get(session["user_id"])
    data = request.get_json() or {}
    user.available_hours = max(float(data.get("available_hours", user.available_hours)), 0.5)
    db.session.commit()
    DailyBriefingCache.query.filter_by(user_id=user.id, date=datetime.utcnow().date()).delete()
    db.session.commit()
    return jsonify(replan_for_user(user))
