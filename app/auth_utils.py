"""
Authorization helpers for ConsultTrack.
"""

from functools import wraps

from flask import abort
from flask_login import current_user, login_required


def admin_required(view):
    """
    Restrict access to authenticated administrators.

    Returns HTTP 403 for authenticated users
    without administrator privileges.
    """

    @wraps(view)
    @login_required
    def wrapped_view(*args, **kwargs):

        if not current_user.is_admin:
            abort(403)

        return view(*args, **kwargs)

    return wrapped_view