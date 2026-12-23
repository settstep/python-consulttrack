"""
ConsultTrack SQLite database backup.

Creates a consistent backup of the application database
without stopping the running Flask application.
"""

import sqlite3
import re

from datetime import datetime, timedelta
from pathlib import Path

from app import create_app
from app.extensions import db

from contextlib import closing



def cleanup_old_backups(backup_directory, retention_days):
    """
    Remove expired automatic backups.

    Keep at least the two newest backups.
    Ignore manually created backup files.
    """

    if retention_days < 1:
        raise ValueError("Backup retention must be at least one day.")

    cutoff = datetime.now() - timedelta(days=retention_days)

    # Match only automatically generated ConsultTrack backups.
    pattern = re.compile(
        r"consulttrack_(\d{4}-\d{2}-\d{2}_"
        r"\d{2}-\d{2}-\d{2}-\d{6})\.db"
    )

    backups = []

    for backup_file in backup_directory.glob("consulttrack_*.db"):

        if not backup_file.is_file() or backup_file.is_symlink():
            continue

        match = pattern.fullmatch(backup_file.name)

        if not match:
            continue

        backup_date = datetime.strptime(
            match.group(1),
            "%Y-%m-%d_%H-%M-%S-%f"
        )

        backups.append((backup_date, backup_file))

    # Sort newest first.
    backups.sort(key=lambda item: item[0], reverse=True)

    # Never delete the two newest automatic backups.
    for backup_date, backup_file in backups[2:]:

        if backup_date < cutoff:

            backup_file.unlink()

            print(f"Deleted expired backup: {backup_file.name}")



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

        # Get the configured backup directory.
        configured_directory = app.config.get(
            "BACKUP_DIRECTORY"
        )

        if configured_directory:
            backup_directory = Path(configured_directory)
        else:
            # Default location next to the application directory.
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
            # Remove expired automatic backups.
            cleanup_old_backups(
                backup_directory,
                app.config["BACKUP_RETENTION_DAYS"]
            )

        except Exception:
            temporary_path.unlink(missing_ok=True)
            raise

        print("Backup completed successfully.")
        print("Integrity check: OK")


if __name__ == "__main__":
    backup_database()