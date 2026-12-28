"""
Promote an existing ConsultTrack user to administrator.

Run locally from the command line.
"""

from getpass import getpass

from app import create_app
from app.extensions import db
from app.models import User


def promote_user():
    """
    Grant administrator privileges to an existing user.

    Requires the user's current password to prevent
    accidental or unauthorized promotion.
    """

    app = create_app()

    with app.app_context():

        username = input("Username: ").strip()

        user = db.session.execute(
            db.select(User).filter_by(username=username)
        ).scalar_one_or_none()

        if user is None:
            print("User not found.")
            return

        if user.is_admin:
            print("User is already an administrator.")
            return

        password = getpass("User password: ")

        if not user.check_password(password):
            print("Invalid password.")
            return

        user.is_admin = True
        db.session.commit()

        print(f"User '{username}' promoted to administrator.")


if __name__ == "__main__":
    promote_user()