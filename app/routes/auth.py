"""
Authentication routes for ConsultTrack.
"""

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for
)

from flask_login import (
    login_user,
    logout_user,
    current_user
)

from app.extensions import db
from app.models import User

from app.extensions import limiter



auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def login():
    """
    Authenticate a user with username and password.
    """

    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    error = None

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = db.session.execute(
            db.select(User).filter_by(username=username)
        ).scalar_one_or_none()

        if (
            user is not None
            and user.is_active
            and user.check_password(password)
        ):
            login_user(user)

            return redirect(url_for("main.index"))

        error = "Invalid username or password."

    return render_template(
        "login.html",
        error=error
    )


@auth_bp.route("/logout", methods=["POST"])
def logout():
    """
    Log out the current user.
    """

    logout_user()

    return redirect(url_for("auth.login"))