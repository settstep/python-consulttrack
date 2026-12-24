from flask import (
    Blueprint,
    render_template,
    request,
    session,
    redirect,
    url_for
)

from app.extensions import db
from app.models import Settings
from flask import current_app
from flask_login import login_required


settings_bp = Blueprint("settings", __name__)


@settings_bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    """
    Display and update application settings.

    Language preferences are stored per browser session.
    Organization settings are stored in the database.
    """

    # Load the application-wide settings.
    app_settings = db.session.execute(
        db.select(Settings)
        .order_by(Settings.id)
    ).scalars().first()

    if request.method == "POST":

        action = request.form.get("action")

        # Save the selected language in the browser session.
        if action == "save_language":
            language = request.form.get("language", "").lower()
            if language in ("de", "en"):
                session["language"] = language
                session.permanent = True
                return redirect(
                    url_for(
                        "settings.settings",
                        language=language
                    )
                )

        # Save the organization name in the database.
        elif action == "save_organization":
            organization_name = request.form.get(
                "organization_name", ""
            ).strip()
            if organization_name and len(organization_name) <= 200:
                if app_settings is None:
                    app_settings = Settings(
                        organization_name=organization_name
                    )
                    db.session.add(app_settings)
                else:
                    app_settings.organization_name = organization_name
                db.session.commit()

        return redirect(
            url_for("settings.settings")
        )

    current_language = session.get("language", "de")

    organization_name = (
        app_settings.organization_name
        if app_settings
        else current_app.config["DEFAULT_ORGANIZATION_NAME"]

    )

    return render_template(
        "settings.html",
        current_language=current_language,
        organization_name=organization_name
    )