"""
Tests for ConsultTrack backup retention.

Uses temporary files only.
No real backups are modified.
"""

from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from backup_consulttrack import cleanup_old_backups


def create_test_backup(directory, days_old):
    """
    Create a simulated backup file with a given age.
    """

    backup_date = datetime.now() - timedelta(days=days_old)

    filename = (
        "consulttrack_"
        + backup_date.strftime("%Y-%m-%d_%H-%M-%S-%f")
        + ".db"
    )

    backup_path = Path(directory) / filename

    backup_path.write_text("TEST BACKUP")

    return backup_path


def test_backup_retention():
    """
    Test automatic deletion of expired backups.
    """

    with TemporaryDirectory() as directory:

        # Create simulated automatic backups.
        backup_45 = create_test_backup(directory, 45)
        backup_40 = create_test_backup(directory, 40)
        backup_10 = create_test_backup(directory, 10)
        backup_1 = create_test_backup(directory, 1)

        # Create a manually named backup.
        manual_backup = Path(directory) / "consulttrack-before-dev5.db"
        manual_backup.write_text("MANUAL BACKUP")

        # Apply the retention policy.
        cleanup_old_backups(
            Path(directory),
            retention_days=30
        )

        # Old automatic backups should be deleted.
        assert not backup_45.exists()
        assert not backup_40.exists()

        # Recent backups should remain.
        assert backup_10.exists()
        assert backup_1.exists()

        # Manually named backups must remain untouched.
        assert manual_backup.exists()

        print("Backup retention test passed!")





def test_minimum_backup_count():
    """
    Ensure that at least two automatic backups are retained,
    even if both are older than the retention period.
    """

    with TemporaryDirectory() as directory:

        backup_60 = create_test_backup(directory, 60)
        backup_50 = create_test_backup(directory, 50)

        cleanup_old_backups(
            Path(directory),
            retention_days=30
        )

        assert backup_60.exists()
        assert backup_50.exists()

        print("Minimum backup count test passed!")




if __name__ == "__main__":
    test_backup_retention()
    test_minimum_backup_count()