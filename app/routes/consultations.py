from flask import Blueprint, render_template

consultation_bp = Blueprint(
    "consultation",
    __name__
)


@consultation_bp.route("/consultations")
def consultation_list():

    return render_template(
        "consultations.html"
    )