"""
Account management routes for ConsultTrack.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from app.extensions import db


account_bp = Blueprint("account", __name__)


@account_bp.route(
    "/account/change-password",
    methods=["GET", "POST"]
)
@login_required
def change_password():
    """
    Allow authenticated users to change their password.

    The current password must be verified before the
    new password can be saved.
    """

    if request.method == "POST":

        current_password = request.form.get(
            "current_password", ""
        )

        new_password = request.form.get(
            "new_password", ""
        )

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        if not current_user.check_password(current_password):

            flash(
                "Current password is incorrect.",
                "danger"
            )

        elif len(new_password) < 12:

            flash(
                "Password must contain at least 12 characters.",
                "danger"
            )

        elif new_password != confirm_password:

            flash(
                "New passwords do not match.",
                "danger"
            )

        else:

            current_user.set_password(new_password)

            db.session.commit()

            flash(
                "Password changed successfully.",
                "success"
            )

            return redirect(
                url_for("account.change_password")
            )

    return render_template("change_password.html")
