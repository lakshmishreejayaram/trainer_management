"""Flask application factory and entry point for the Trainer Management Platform."""

import os
from flask import Flask, render_template
from flask_login import current_user

from config import config_by_name
from extensions import csrf, db, login_manager
from models import Notification
from routes import register_blueprints
from seed import seed_database


def create_app(config_name: str | None = None) -> Flask:
    """Create and configure the Flask application."""
    env_name = config_name or os.environ.get("FLASK_ENV", "development")
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_by_name.get(env_name, config_by_name["development"]))

    if not app.config.get("TESTING"):
        if not os.path.isdir(app.instance_path):
            os.makedirs(app.instance_path, exist_ok=True)
        if not os.path.isdir(app.config["UPLOAD_FOLDER"]):
            os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    register_blueprints(app)

    @app.context_processor
    def inject_notifications():
        if current_user.is_authenticated:
            unread_count = Notification.query.filter_by(
                user_id=current_user.id, is_read=False
            ).count()
            recent = (
                Notification.query.filter_by(user_id=current_user.id)
                .order_by(Notification.created_at.desc())
                .limit(5)
                .all()
            )
            return {
                "unread_notifications_count": unread_count,
                "recent_notifications": recent,
            }
        return {"unread_notifications_count": 0, "recent_notifications": []}

    @app.errorhandler(403)
    def forbidden(_err):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_err):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(_err):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    @app.cli.command("init-db")
    def init_db_command():
        """Create database tables."""
        db.create_all()
        print("Database tables created.")

    @app.cli.command("seed-db")
    def seed_db_command():
        """Initialize and seed sample data."""
        created = seed_database(force=False)
        print("Database seeded." if created else "Database already contains data.")

    if not app.config.get("TESTING"):
        with app.app_context():
            seed_database(force=False)

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True)
