import click
from flask import Flask
from sqlalchemy import text
from app.extensions import db as db_instance
from app.db import init_db

# Import model modules so SQLAlchemy registers both 'users' and 'vehicles' tables
from app.models import user, vehicle


def create_app(config_class=None):
    app = Flask(__name__)

    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///panther_parking.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'dev-secret-key'

    if config_class is not None:
        if isinstance(config_class, dict):
            app.config.from_mapping(config_class)
        else:
            app.config.from_object(config_class)

    # Initialize extensions
    db_instance.init_app(app)

    # Register Blueprints
    from app.routes.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    from app.routes.lots import bp as lots_bp
    app.register_blueprint(lots_bp, url_prefix='/lots')

    from app.vehicles.routes import vehicles_bp
    app.register_blueprint(vehicles_bp)

    from app.routes.permits import bp as permits_bp
    app.register_blueprint(permits_bp, url_prefix='/permits')

    @app.cli.command("make-admin")
    @click.argument("email")
    def make_admin_command(email):
        """Promote a registered user account to admin."""
        from app.repositories import user_repository
        if user_repository.set_role_by_email(email, "admin"):
            click.echo(f"Promoted {email} to admin.")
        else:
            click.echo(f"No user found with email {email}.")

    if not app.config.get("TESTING"):
        with app.app_context():
            db_instance.create_all()
            db_instance.session.execute(text("""
                CREATE TABLE IF NOT EXISTS lot (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    zone TEXT DEFAULT '',
                    capacity INTEGER NOT NULL,
                    total_spaces INTEGER NOT NULL,
                    occupied INTEGER NOT NULL DEFAULT 0
                )
            """))
            db_instance.session.execute(text("""
                CREATE TABLE IF NOT EXISTS permit (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    license_plate TEXT NOT NULL,
                    vehicle_label TEXT NOT NULL,
                    zone TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending'
                )
            """))
            db_instance.session.commit()

    return app
