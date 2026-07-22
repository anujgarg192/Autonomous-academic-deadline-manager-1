from datetime import datetime

from flask import Flask, jsonify, request, session
from flask_cors import CORS

from analytics.routes import analytics_bp
from auth.routes import auth_bp, login_required
from config import SECRET_KEY, DATABASE_URL, STUDY_START_HOUR
from database import init_db
from llm.groq_client import daily_briefing, explain_priority
from models import DailyBriefingCache, Task, User
from scheduler.scheduler import mark_missed_tasks, replan_for_user, run_simulation
from tasks.routes import tasks_bp


def create_app():
    """Create Flask app and register all API blueprints."""
    app = Flask(__name__)
    app.config["SECRET_KEY"] = SECRET_KEY
    app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    CORS(
        app,
        supports_credentials=True,
        origins=[
            "http://localhost:5173",
            "http://localhost:5174",
            "http://127.0.0.1:5173",
            "http://127.0.0.1:5174",
        ],
    )
    init_db(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(analytics_bp)

    @app.get("/api/schedule/today")
    @login_required
    def get_today_schedule():
        """Return today's blocks and overload state after missed-task cleanup."""
        user = User.query.get(session["user_id"])
        mark_missed_tasks(user.id)
        replanned = replan_for_user(user, study_start_hour=STUDY_START_HOUR)
        today = datetime.utcnow().date().isoformat()
        today_blocks = [b for b in replanned["schedule"] if b["scheduled_date"] == today]
        return jsonify({**replanned, "today_schedule": today_blocks})

    @app.get("/api/schedule/week")
    @login_required
    def get_week_schedule():
        """Return full planned week blocks with overload state."""
        user = User.query.get(session["user_id"])
        return jsonify(replan_for_user(user, study_start_hour=STUDY_START_HOUR))

    @app.post("/api/schedule/simulate")
    @login_required
    def simulate_schedule():
        """Run what-if simulation fully in memory."""
        user = User.query.get(session["user_id"])
        return jsonify(run_simulation(user, payload=request.get_json() or {}, study_start_hour=STUDY_START_HOUR))

    @app.get("/api/llm/briefing")
    @login_required
    def get_briefing():
        """Return cached daily briefing or generate a new one."""
        user = User.query.get(session["user_id"])
        today = datetime.utcnow().date()
        cache = DailyBriefingCache.query.filter_by(user_id=user.id, date=today).first()
        if cache:
            return jsonify({"briefing": cache.briefing_text, "cached": True})

        replanned = replan_for_user(user, study_start_hour=STUDY_START_HOUR)
        due_48 = [
            t for t in replanned["tasks"]
            if 0 <= (datetime.fromisoformat(t["deadline"]) - datetime.utcnow()).total_seconds() <= 172800
        ]
        payload = {
            "today_tasks": [b["task_title"] for b in replanned["schedule"] if b["scheduled_date"] == today.isoformat()],
            "total_hours_today": sum(
                (
                    datetime.strptime(b["end_time"], "%H:%M") - datetime.strptime(b["start_time"], "%H:%M")
                ).seconds / 3600.0
                for b in replanned["schedule"]
                if b["scheduled_date"] == today.isoformat()
            ),
            "overload_status": replanned.get("overloaded", False),
            "due_today": [t["title"] for t in replanned["tasks"] if t["deadline"].startswith(today.isoformat())],
            "upcoming_48h": [t["title"] for t in due_48],
        }
        try:
            text = daily_briefing(payload)
        except Exception:
            text = f"You have {len(payload['today_tasks'])} tasks today. Stay focused!"
        cache = DailyBriefingCache(user_id=user.id, date=today, briefing_text=text)
        from database import db
        db.session.add(cache)
        db.session.commit()
        return jsonify({"briefing": text, "cached": False})

    @app.get("/api/llm/explain/<int:task_id>")
    @login_required
    def explain_task(task_id):
        """Explain why a task rank/score is what it is."""
        task = Task.query.filter_by(id=task_id, user_id=session["user_id"]).first()
        if not task:
            return jsonify({"error": "Task not found"}), 404
        payload = {
            "title": task.title,
            "deadline": task.deadline.isoformat(),
            "hours_remaining": max((task.deadline - datetime.utcnow()).total_seconds() / 3600.0, 0),
            "score": task.priority_score,
            "type": task.priority_type,
            "difficulty": task.difficulty,
        }
        try:
            explanation = explain_priority(payload)
            return jsonify({"explanation": explanation})
        except Exception:
            return jsonify({"explanation": payload})

    @app.get("/api/health")
    def health():
        """Health check endpoint for quick sanity checks."""
        return jsonify({"status": "ok"})

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
