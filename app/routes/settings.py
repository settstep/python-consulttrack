from flask import (
    Blueprint,
    render_template,
    request,
    session,
    redirect,
    url_for
)

settings_bp = Blueprint("settings", __name__)


@settings_bp.route("/settings", methods=["GET", "POST"])
def settings():

    if request.method == "POST":

        language = request.form.get("language")

        if language in ("de", "en"):
            session["language"] = language
            session.permanent = True

        return redirect(
            url_for("settings.settings")
        )

    current_language = session.get("language", "de")

    return render_template(
        "settings.html",
        current_language=current_language
    )