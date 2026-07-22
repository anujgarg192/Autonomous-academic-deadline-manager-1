from datetime import datetime, timedelta

import bcrypt

from app import create_app
from database import db
from models import Task, User
from scheduler.scheduler import replan_for_user


def run_seed():
    """Seed one demo user and sample tasks from project specification."""
    app = create_app()
    with app.app_context():
        user = User.query.filter_by(username="testuser").first()
        if not user:
            user = User(
                username="testuser",
                password_hash=bcrypt.hashpw("test123".encode("utf-8"), bcrypt.gensalt()).decode("utf-8"),
                available_hours=6.0,
            )
            db.session.add(user)
            db.session.commit()

        Task.query.filter_by(user_id=user.id).delete()
        now = datetime.utcnow()
        tasks = [
            Task(user_id=user.id, title="OS Exam", deadline=now + timedelta(hours=12), estimated_hours=5, priority_type="exam", difficulty="hard", status="pending"),
            Task(user_id=user.id, title="DAA Assignment", deadline=now + timedelta(hours=36), estimated_hours=3, priority_type="assignment", difficulty="medium", status="pending"),
            Task(user_id=user.id, title="NLP Lab Report", deadline=now + timedelta(hours=48), estimated_hours=2, priority_type="assignment", difficulty="easy", status="pending"),
            Task(user_id=user.id, title="Read ML Paper", deadline=now + timedelta(hours=72), estimated_hours=1, priority_type="general", difficulty="easy", status="pending"),
        ]
        db.session.add_all(tasks)
        db.session.commit()
        replan_for_user(user)
        print("Seeded demo data for testuser / test123")


if __name__ == "__main__":
    run_seed()
