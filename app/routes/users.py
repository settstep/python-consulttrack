"""
Administrator routes for user management.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_babel import gettext as _
from flask_login import current_user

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

# Route for creating a new user
@users_bp.route("/users/new", methods=["GET", "POST"])
@admin_required
def user_new():
    """
    Allow administrators to create new user accounts.

    Passwords are validated and stored as secure hashes.
    New accounts receive no administrator privileges.
    """

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or len(username) > 100:
            flash(_("Invalid username."), "danger")

        elif len(password) < 12:
            flash(
                _("Password must contain at least 12 characters."),
                "danger"
            )

        elif password != confirm_password:
            flash(_("Passwords do not match."), "danger")

        else:
            existing_user = db.session.execute(
                db.select(User).filter_by(username=username)
            ).scalar_one_or_none()

            if existing_user:
                flash(_("Username already exists."), "danger")

            else:
                user = User(
                    username=username,
                    active=True,
                    is_admin=False
                )

                user.set_password(password)

                db.session.add(user)
                db.session.commit()

                flash(_("User created successfully."), "success")

                return redirect(url_for("users.user_list"))

    return render_template("user_form.html")









##########################
# Route for toggling the active status of a user accountq
##########################
@users_bp.route(
    "/users/<int:user_id>/toggle-active",
    methods=["POST"]
)
@admin_required
def user_toggle_active(user_id):
    """
    Toggle the active status of a user account.

    Prevent administrators from disabling themselves
    or the last active administrator.
    """

    user = db.get_or_404(User, user_id)

    # Prevent administrators from disabling themselves.
    if user.id == current_user.id and user.active:
        flash(
            _("You cannot deactivate your own account."),
            "danger"
        )
        return redirect(url_for("users.user_list"))

    # Prevent disabling the last active administrator.
    if user.active and user.is_admin:

        active_admin_count = db.session.scalar(
            db.select(db.func.count(User.id)).where(
                User.is_admin.is_(True),
                User.active.is_(True)
            )
        )

        if active_admin_count <= 1:
            flash(
                _("The last active administrator cannot be deactivated."),
                "danger"
            )
            return redirect(url_for("users.user_list"))

    user.active = not user.active

    db.session.commit()

    flash(
        _("User status updated successfully."),
        "success"
    )

    return redirect(url_for("users.user_list"))







##########################
# Route for resetting a user's password
##########################
@users_bp.route(
    "/users/<int:user_id>/reset-password",
    methods=["GET", "POST"]
)
@admin_required
def user_reset_password(user_id):
    """
    Allow administrators to reset a user's password.

    The administrator assigns a new password without
    needing to know the user's current password.
    """

    user = db.get_or_404(User, user_id)

    if request.method == "POST":

        password = request.form.get("password", "")
        confirm_password = request.form.get(
            "confirm_password", ""
        )

        if len(password) < 12:
            flash(
                _("Password must contain at least 12 characters."),
                "danger"
            )

        elif password != confirm_password:
            flash(
                _("Passwords do not match."),
                "danger"
            )

        else:
            user.set_password(password)
            db.session.commit()

            flash(
                _("Password reset successfully."),
                "success"
            )

            return redirect(
                url_for("users.user_list")
            )

    return render_template(
        "user_reset_password.html",
        user=user
    )






##########################
# Route for deleting a user
##########################
@users_bp.route(
    "/users/<int:user_id>/delete",
    methods=["POST"]
)
@admin_required
def user_delete(user_id):
    """
    Permanently delete a user account.

    Prevent administrators from deleting themselves
    or the last active administrator.
    """

    user = db.get_or_404(User, user_id)

    # Prevent deleting your own account.
    if user.id == current_user.id:
        flash(
            _("You cannot delete your own account."),
            "danger"
        )
        return redirect(url_for("users.user_list"))

    # Protect the last active administrator.
    if user.is_admin and user.active:

        active_admin_count = db.session.scalar(
            db.select(db.func.count(User.id)).where(
                User.is_admin.is_(True),
                User.active.is_(True)
            )
        )

        if active_admin_count <= 1:
            flash(
                _("The last active administrator cannot be deleted."),
                "danger"
            )
            return redirect(url_for("users.user_list"))

    username = user.username

    db.session.delete(user)
    db.session.commit()

    flash(
        _("User deleted successfully."),
        "success"
    )

    return redirect(url_for("users.user_list"))