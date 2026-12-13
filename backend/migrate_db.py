"""Upgrade the PantryPal database before starting the application."""

from pathlib import Path

from alembic.script import ScriptDirectory
from flask_migrate import stamp, upgrade
from sqlalchemy import inspect

from app import create_app
from app.models import db


MIGRATIONS_DIR = Path(__file__).resolve().parent / "migrations"


def migrate_database():
    app = create_app()

    with app.app_context():
        if not inspect(db.engine).has_table("alembic_version"):
            # Existing databases may have been initialized with db.create_all().
            # Create newly added model tables before recording the base revision.
            db.create_all()

            migrate_extension = app.extensions["migrate"].migrate
            config = migrate_extension.get_config(str(MIGRATIONS_DIR))
            base_revision = ScriptDirectory.from_config(config).get_base()
            if base_revision is None:
                raise RuntimeError("No base revision found in the migrations directory.")

            stamp(directory=str(MIGRATIONS_DIR), revision=base_revision)

        upgrade(directory=str(MIGRATIONS_DIR), revision="head")


if __name__ == "__main__":
    migrate_database()
