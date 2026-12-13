from flask import Blueprint, render_template, request, redirect, url_for, send_file

from app.extensions import db
from app.models import Consultation, Advisor

from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from io import BytesIO

from app.constants import (DISABILITY_TYPES, CONTACT_TYPES, MONTHS)

consultation_bp = Blueprint(
    "consultation",
    __name__
)


@consultation_bp.route("/consultations")
def consultation_list():

    consultations = Consultation.query.order_by(
        Consultation.consultation_date.desc()
    ).all()

    return render_template(
        "consultations.html",
        consultations=consultations
    )



# Export consultations to an Excel file
@consultation_bp.route("/consultations/export")
def consultation_export():
    consultations = Consultation.query.order_by(
        Consultation.consultation_date
    ).all()
    workbook = Workbook()
    sheet = workbook.active
    # Get the first advisor to include in the title
    advisor = Advisor.query.first()
    # Get the first year of consultations if available, otherwise use the current year
    year = consultations[0].consultation_date.year if consultations else datetime.now().year
    # Define header styles for the Excel sheet
    header_fill = PatternFill(
        fill_type="solid",
        fgColor="FFFF00"
    )
    header_font = Font(
        name="Calibri",
        bold=True,
        size=16
    )
    # Apply header styles to the title cell
    sheet["B1"] = (
        f"Übersicht der Beratungen "
        f"{advisor.name}, "
        f"EUTB OAL "
        f"{year}"
    )
    # Apply header styles to the first row (title row)
    for col in range(1, 16):
        cell = sheet.cell(
            row=1,
            column=col
        )

        cell.fill = header_fill
        cell.font = header_font
        
    # Apply the header fill and font to the title cell
    sheet.title = "EUTB OAL"
    sheet.append([
        "Anzahl",
        "Date",
        "Advisor",
        "Disability Type",
        "GdB",
        "Postal Code",
        "Topic",
        "Contact Type",
        "Initial Consultation",
        "Follow-Up Number",
        "Referral",
        "Relative Consultation",
        "Information Request",
        "Consultation With Companion",
        "RS"
    ])
    for index, consultation in enumerate(consultations, start=1):
        sheet.append([
            index,
            consultation.consultation_date,
            consultation.advisor.initials,
            consultation.disability_type,
            consultation.gdb,
            consultation.postal_code,
            consultation.topic,
            consultation.contact_type,
            consultation.initial_consultation,
            consultation.follow_up_number,
            consultation.referral,
            consultation.relative_consultation,
            consultation.information_request,
            consultation.consultation_with_companion,
            consultation.rs
        ])
    output = BytesIO()
    workbook.save(output)
    output.seek(0)
    return send_file(
        output,
        as_attachment=True,
        download_name="consultations.xlsx",
        mimetype=(
            "application/"
            "vnd.openxmlformats-"
            "officedocument."
            "spreadsheetml.sheet"
        )
    )



@consultation_bp.route(
    "/consultations/new",
    methods=["GET", "POST"]
)
def consultation_new():
    from datetime import date
    from app.constants import (DISABILITY_TYPES, CONTACT_TYPES, MONTHS)
    from app.constants import (MIN_GDB, MAX_GDB, GDB_STEP)

    today = date.today()

    advisors = Advisor.query.filter_by(
        active=True
    ).order_by(
        Advisor.name
    ).all()

    if request.method == "POST":
        initial_consultation = (request.form["consultation_type"] == "initial")
        follow_up_number = (
            0
            if initial_consultation
            else int(request.form.get("follow_up_number", 1)))
        referral = (
            request.form["referral"]
            if "has_referral" in request.form
            else None
        )
        relative_consultation = ("relative_consultation" in request.form)
        information_request = ("information_request" in request.form)
        consultation_with_companion = ("consultation_with_companion" in request.form)
        gdb = request.form.get("gdb")
        gdb = int(gdb) if gdb else None
        rs=request.form.get("rs")

        # Ensure gdb is within the allowed range (MIN_GDB to MAX_GDB)
        if gdb is not None:
            if gdb < MIN_GDB:
                gdb = MIN_GDB
            if gdb > MAX_GDB:
                gdb = MAX_GDB

        # Create a new Consultation instance with the provided form data
        consultation = Consultation(
            consultation_date=date(int(request.form["year"]), int(request.form["month"]), 1),
            advisor_id=request.form["advisor_id"],
            disability_type=",".join(request.form.getlist("disability_type")),
            postal_code=request.form["postal_code"],
            topic=request.form["topic"],
            contact_type=request.form["contact_type"],
            initial_consultation=initial_consultation,
            follow_up_number=follow_up_number,
            referral=referral,
            relative_consultation=relative_consultation,
            information_request=information_request,
            consultation_with_companion=consultation_with_companion,
            gdb=gdb,
            rs=rs
        )

        db.session.add(consultation)
        db.session.commit()

        return redirect(
            url_for("consultation.consultation_list")
        )

    selected_disabilities = []

    gdb_values = list(
        range(
            MIN_GDB,
            MAX_GDB + 1,
            GDB_STEP
        )
    )    

    return render_template(
        "consultation_form.html",
        advisors=advisors,
        today=today,
        disability_types=DISABILITY_TYPES,
        contact_types=CONTACT_TYPES,
        min_gdb=MIN_GDB,
        max_gdb=MAX_GDB,
        months=MONTHS,
        current_month=today.month,
        current_year=today.year,
        selected_disabilities=selected_disabilities,
        consultation=None,
        gdb_values=gdb_values
    )




@consultation_bp.route(
    "/consultations/<int:consultation_id>/edit",
    methods=["GET", "POST"]
)
def consultation_edit(consultation_id):
    from app.constants import (MIN_GDB, MAX_GDB, GDB_STEP)

    consultation = Consultation.query.get_or_404(
        consultation_id
    )

    advisors = Advisor.query.filter_by(
        active=True
    ).order_by(
        Advisor.name
    ).all()

    if request.method == "POST":
        from datetime import date
        consultation.consultation_date = date(int(request.form["year"]), int(request.form["month"]), 1)

        consultation.advisor_id = request.form["advisor_id"]

        consultation.postal_code = request.form["postal_code"]

        consultation.gdb = (
            int(request.form["gdb"])
            if request.form["gdb"]
            else None
        )
        # Ensure gdb is within the allowed range (MIN_GDB to MAX_GDB)
        if consultation.gdb is not None:
            if consultation.gdb < MIN_GDB:
                consultation.gdb = MIN_GDB
            if consultation.gdb > MAX_GDB:
                consultation.gdb = MAX_GDB

        consultation.topic = request.form["topic"]
        consultation.disability_type = ",".join(
            request.form.getlist("disability_type")
        )
        consultation.contact_type = request.form["contact_type"]
        initial_consultation = (request.form["consultation_type"] == "initial")
        consultation.follow_up_number = (
            0
            if consultation.initial_consultation
            else int(
                request.form.get(
                    "follow_up_number",
                    1
                )
            )
        )
        consultation.referral = (
            request.form["referral"]
            if "has_referral" in request.form
            else None
        )
        consultation.relative_consultation = (
            "relative_consultation" in request.form
        )
        consultation.information_request = (
            "information_request" in request.form
        )
        consultation.consultation_with_companion = (
            "consultation_with_companion" in request.form
        )
        consultation.rs = request.form.get("rs")

        db.session.commit()

        return redirect(
            url_for(
                "consultation.consultation_list"
            )
        )



    selected_disabilities = []
    if consultation.disability_type:
        selected_disabilities = (
            consultation.disability_type.split(",")
        )

    current_month = consultation.consultation_date.month
    current_year = consultation.consultation_date.year

    gdb_values = list(
        range(
            MIN_GDB,
            MAX_GDB + 1,
            GDB_STEP
        )
    )

    return render_template(
        "consultation_form.html",
        consultation=consultation,
        advisors=advisors,
        disability_types=DISABILITY_TYPES,
        contact_types=CONTACT_TYPES,
        selected_disabilities=selected_disabilities,
        months=MONTHS,
        current_month=current_month,
        current_year=current_year,
        gdb_values=gdb_values
    )


@consultation_bp.route(
    "/consultations/<int:consultation_id>/delete",
    methods=["POST"]
)
def consultation_delete(consultation_id):
    consultation = (
        Consultation.query.get_or_404(
            consultation_id
        )
    )
    db.session.delete(
        consultation
    )
    db.session.commit()
    return redirect(
        url_for(
            "consultation.consultation_list"
        )
    )