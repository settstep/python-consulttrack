"""
Database model for ConsultTrack application users.
"""

from flask_login import UserMixin
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from app.extensions import db


class User(UserMixin, db.Model):
    """
    Represents a user authorized to access ConsultTrack.
    """

    __tablename__ = "users"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    username = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    # Admin flag indicating whether the user has administrative privileges.
    is_admin = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    @property
    def is_active(self):
        """Return whether this account is active."""
        return self.active

    def set_password(self, password):
        """Generate a secure password hash."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verify a password against its stored hash."""
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"