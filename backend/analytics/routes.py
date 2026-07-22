from datetime import datetime, timedelta

from flask import Blueprint, jsonify, session

from auth.routes import login_required
from models import Analytics

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


@analytics_bp.get("")
@login_required
def get_analytics():
    """Return last 7 days analytics for the user."""
    user_id = session["user_id"]
    today = datetime.utcnow().date()
    since = today - timedelta(days=6)
    rows = (
        Analytics.query.filter(Analytics.user_id == user_id, Analytics.date >= since)
        .order_by(Analytics.date.asc())
        .all()
    )
    return jsonify(
        [
            {
                "date": r.date.isoformat(),
                "tasks_completed": r.tasks_completed,
                "tasks_missed": r.tasks_missed,
                "hours_scheduled": r.hours_scheduled,
                "hours_completed": r.hours_completed,
            }
            for r in rows
        ]
    )
