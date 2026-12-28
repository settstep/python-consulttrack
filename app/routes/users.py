"""
Administrator routes for user management.
"""

from flask import Blueprint, render_template

from app.auth_utils import admin_required
from app.extensions import db
from app.models import User


users_bp = Blueprint("users", __name__)


@users_bp.route("/users")
@admin_required
def user_list():
    """
    Display all registered application users.

    Access is restricted to administrators.
    """

    users = db.session.execute(
        db.select(User).order_by(User.username)
    ).scalars().all()

    return render_template(
        "users.html",
        users=users
    )