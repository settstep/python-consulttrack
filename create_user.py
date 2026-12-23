"""
Create a new ConsultTrack user account.
"""

from getpass import getpass

from app import create_app
from app.extensions import db
from app.models import User


def create_user():
    """
    Create a user with a securely hashed password.
    """

    app = create_app()

    with app.app_context():

        username = input("Username: ").strip()

        if not username or len(username) > 100:
            print("Invalid username.")
            return

        # Check whether the username already exists.
        existing_user = db.session.execute(
            db.select(User).filter_by(username=username)
        ).scalar_one_or_none()

        if existing_user:
            print("Username already exists.")
            return

        password = getpass("Password: ")
        password_confirm = getpass("Confirm password: ")

        if len(password) < 12:
            print("Password must contain at least 12 characters.")
            return

        if password != password_confirm:
            print("Passwords do not match.")
            return

        # Create the user.
        user = User(
            username=username,
            active=True
        )

        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        print(f"User '{username}' created successfully.")


if __name__ == "__main__":
    create_user()