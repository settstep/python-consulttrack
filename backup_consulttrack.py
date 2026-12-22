"""
ConsultTrack SQLite database backup.

Creates a consistent backup of the application database
without stopping the running Flask application.
"""

import sqlite3
from datetime import datetime
from pathlib import Path

from app import create_app
from app.extensions import db

from contextlib import closing


def backup_database():
    """
    Create and verify a timestamped SQLite database backup.

    Backups are stored outside the application directory.
    """

    app = create_app()

    with app.app_context():

        # Get the actual database path from SQLAlchemy.
        database_path = Path(db.engine.url.database)

        if not database_path.is_file():
            raise FileNotFoundError(
                f"Database not found: {database_path}"
            )

        # Store backups outside the project directory.
        backup_directory = (
            database_path.parent.parent
            / "consulttrack-backups"
        )

        backup_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        timestamp = datetime.now().strftime(
            "%Y-%m-%d_%H-%M-%S-%f"
        )

        backup_path = backup_directory / (
            f"consulttrack_{timestamp}.db"
        )

        temporary_path = backup_path.with_suffix(".db.tmp")

        print(f"Source: {database_path}")
        print(f"Backup: {backup_path}")

        try:
            # Create a consistent SQLite backup.
            with closing(
                sqlite3.connect(
                    f"file:{database_path.as_posix()}?mode=ro",
                    uri=True
                )
            ) as source:

                with closing(
                    sqlite3.connect(temporary_path)
                ) as destination:

                    source.backup(destination)

                    # Verify database integrity.
                    result = destination.execute(
                        "PRAGMA integrity_check"
                    ).fetchone()

                    if result[0] != "ok":
                        raise RuntimeError(
                            f"Backup integrity check failed: {result[0]}"
                        )

            # Both SQLite connections are closed here.

            # Publish only successfully verified backups.
            temporary_path.replace(backup_path)

        except Exception:
            temporary_path.unlink(missing_ok=True)
            raise

        print("Backup completed successfully.")
        print("Integrity check: OK")


if __name__ == "__main__":
    backup_database()