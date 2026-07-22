from flask_sqlalchemy import SQLAlchemy


# Global SQLAlchemy instance initialized by app factory.
db = SQLAlchemy()


def init_db(app):
    """Attach SQLAlchemy to Flask app and create tables."""
    db.init_app(app)
    with app.app_context():
        db.create_all()
