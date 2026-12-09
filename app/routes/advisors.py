from flask import Blueprint, render_template

from app.models.advisor import Advisor

advisor_bp = Blueprint(
    "advisor",
    __name__
)


@advisor_bp.route("/advisors")
def advisor_list():
    advisors = Advisor.query.order_by(
        Advisor.name
    ).all()

    return render_template(
        "advisors.html",
        advisors=advisors
    )