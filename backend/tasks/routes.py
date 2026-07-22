from datetime import datetime

from flask import Blueprint, jsonify, request, session

from auth.routes import login_required
from database import db
from llm.groq_client import parse_nl_task
from models import Analytics, DailyBriefingCache, Task, User
from scheduler.scheduler import replan_for_user, task_to_dict

tasks_bp = Blueprint("tasks", __name__, url_prefix="/api/tasks")


def _invalidate_today_briefing_cache(user_id):
    """Clear today's cached briefing so dashboard reflects latest changes."""
    DailyBriefingCache.query.filter_by(user_id=user_id, date=datetime.utcnow().date()).delete()
    db.session.commit()


def _validate_task_payload(data):
    """Validate task payload with minimum estimated hour requirement."""
    try:
        estimated_hours = float(data.get("estimated_hours", 0))
    except (TypeError, ValueError):
        return None, ("estimated_hours must be a number", 400)
    if estimated_hours < 0.5:
        return None, ("estimated_hours must be at least 0.5", 400)

    try:
        deadline = datetime.fromisoformat((data.get("deadline") or "").replace("Z", ""))
    except ValueError:
        return None, ("deadline must be ISO datetime format", 400)

    payload = {
        "title": (data.get("title") or "").strip(),
        "deadline": deadline,
        "estimated_hours": estimated_hours,
        "priority_type": data.get("priority_type", "general"),
        "difficulty": data.get("difficulty", "medium"),
    }
    if not payload["title"]:
        return None, ("title is required", 400)
    return payload, None


@tasks_bp.get("")
@login_required
def get_tasks():
    """Return all tasks for the logged-in user."""
    user_id = session["user_id"]
    tasks = Task.query.filter_by(user_id=user_id).order_by(Task.deadline.asc()).all()
    return jsonify([task_to_dict(t) for t in tasks])


@tasks_bp.post("")
@login_required
def create_task():
    """Create manual task and trigger automatic replanning."""
    user = User.query.get(session["user_id"])
    payload, error = _validate_task_payload(request.get_json() or {})
    if error:
        return jsonify({"error": error[0]}), error[1]

    task = Task(user_id=user.id, status="pending", **payload)
    db.session.add(task)
    db.session.commit()
    _invalidate_today_briefing_cache(user.id)
    return jsonify(replan_for_user(user))


@tasks_bp.post("/parse")
@login_required
def parse_task():
    """Parse natural language task text via Groq."""
    data = request.get_json() or {}
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "text is required"}), 400
    try:
        parsed = parse_nl_task(text)
    except Exception:
        return jsonify({"error": "AI parsing failed. Please fill manually."}), 502
    return jsonify(parsed)


@tasks_bp.put("/<int:task_id>")
@login_required
def update_task(task_id):
    """Update task and trigger automatic replanning."""
    user = User.query.get(session["user_id"])
    task = Task.query.filter_by(id=task_id, user_id=user.id).first()
    if not task:
        return jsonify({"error": "Task not found"}), 404
    payload, error = _validate_task_payload(request.get_json() or {})
    if error:
        return jsonify({"error": error[0]}), error[1]

    task.title = payload["title"]
    task.deadline = payload["deadline"]
    task.estimated_hours = payload["estimated_hours"]
    task.priority_type = payload["priority_type"]
    task.difficulty = payload["difficulty"]
    db.session.commit()
    _invalidate_today_briefing_cache(user.id)
    return jsonify(replan_for_user(user))


@tasks_bp.delete("/<int:task_id>")
@login_required
def delete_task(task_id):
    """Delete task and trigger automatic replanning."""
    user = User.query.get(session["user_id"])
    task = Task.query.filter_by(id=task_id, user_id=user.id).first()
    if not task:
        return jsonify({"error": "Task not found"}), 404
    db.session.delete(task)
    db.session.commit()
    _invalidate_today_briefing_cache(user.id)
    return jsonify(replan_for_user(user))


@tasks_bp.patch("/<int:task_id>/complete")
@login_required
def complete_task(task_id):
    """Mark task complete and update analytics before replanning."""
    user = User.query.get(session["user_id"])
    task = Task.query.filter_by(id=task_id, user_id=user.id).first()
    if not task:
        return jsonify({"error": "Task not found"}), 404
    task.status = "completed"

    row = Analytics.query.filter_by(user_id=user.id, date=datetime.utcnow().date()).first()
    if not row:
        row = Analytics(
            user_id=user.id,
            date=datetime.utcnow().date(),
            tasks_completed=0,
            tasks_missed=0,
            hours_scheduled=0.0,
            hours_completed=0.0,
        )
        db.session.add(row)
    row.tasks_completed = (row.tasks_completed or 0) + 1
    row.hours_completed = float(row.hours_completed or 0.0) + max(task.estimated_hours, 0.5)

    db.session.commit()
    _invalidate_today_briefing_cache(user.id)
    return jsonify(replan_for_user(user))
