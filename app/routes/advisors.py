from flask import Blueprint, render_template, request, redirect, url_for

from app.extensions import db
from app.models.advisor import Advisor

from flask_login import login_required


advisor_bp = Blueprint(
    "advisor",
    __name__
)


@advisor_bp.route("/advisors")
@login_required
def advisor_list():
    advisors = Advisor.query.order_by(
        Advisor.name
    ).all()

    return render_template(
        "advisors.html",
        advisors=advisors
    )


@advisor_bp.route("/advisors/new", methods=["GET", "POST"])
@login_required
def advisor_new():

    if request.method == "POST":
        
        advisor = Advisor(
            name=request.form["name"],
            initials=request.form["initials"],
            active=request.form["active"] == "true"
        )

        db.session.add(advisor)
        db.session.commit()

        return redirect(
            url_for("advisor.advisor_list")
        )

    return render_template(
        "advisor_form.html",
        advisor=None
    )


@advisor_bp.route("/advisors/<int:advisor_id>/edit", methods=["GET", "POST"])
@login_required
def advisor_edit(advisor_id):

    advisor = Advisor.query.get_or_404(advisor_id)

    if request.method == "POST":

        advisor.name = request.form["name"]
        advisor.initials = request.form["initials"]
        advisor.active = request.form["active"] == "true"

        db.session.commit()

        return redirect(
            url_for("advisor.advisor_list")
        )

    return render_template(
        "advisor_form.html",
        advisor=advisor
    )