from flask import Blueprint, render_template, request, redirect, url_for, send_file, current_app, session

from app.extensions import db
from app.models import Consultation, Advisor, Settings

from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from io import BytesIO

from app.constants import (CONTACT_TYPE_LABELS, DISABILITY_TYPES, CONTACT_TYPES, MONTHS)

from flask_login import login_required

consultation_bp = Blueprint(
    "consultation",
    __name__
)




# Consultation routes and export functionality
@consultation_bp.route("/consultations")
@login_required
def consultation_list():
    # Load or update the selected year.
    if "year" in request.args:
        year = request.args.get("year", type=int)
        if year is not None:
            session["consultation_year"] = year
        else:
            session.pop("consultation_year", None)
    else:
        year = session.get("consultation_year")

    # Load or update the selected advisor.
    if "advisor_id" in request.args:
        advisor_id = request.args.get("advisor_id", type=int)
        if advisor_id is not None:
            session["consultation_advisor_id"] = advisor_id
        else:
            session.pop("consultation_advisor_id", None)
    else:
        advisor_id = session.get("consultation_advisor_id")

    #print(f"year={year}, advisor_id={advisor_id}")
    
    # Initialize the query
    query = Consultation.query
    # Filter consultations by year if provided
    if year:
        query = query.filter(
            db.extract(
                "year",
                Consultation.consultation_date
            ) == year
        )
    # Filter consultations by advisor_id if provided
    if advisor_id:
        query = query.filter(
            Consultation.advisor_id
            == advisor_id
        )

    # Execute the query and get the results
    consultations = (
        query
        .order_by(
            Consultation.consultation_date.desc()
        )
        .all()
    )

    # Count the number of consultations
    consultation_count = len(consultations)

    # Get the list of active advisors and available years for filtering
    advisors = Advisor.query.filter_by(active=True).order_by(Advisor.name).all()
    years = sorted({
        c.consultation_date.year
        for c in Consultation.query.all()},
        reverse=True
        )

    # Map stored contact type values to translated labels.
    contact_type_labels = dict(CONTACT_TYPES)
    
    return render_template(
        "consultations.html",
        consultations=consultations,
        advisors=advisors,
        years=years,
        year=year,
        advisor_id=advisor_id,
        consultation_count=consultation_count,
        contact_type_labels=contact_type_labels
    )




# Helper function to convert boolean values to "Ja" or "Nein"
def yes_no(value):
    return "Ja" if value else "Nein"




# Export consultations to an Excel file
@consultation_bp.route("/consultations/export")
@login_required
def consultation_export():
    # Get the year and advisor_id from the request arguments
    year = request.args.get("year", type=int)
    advisor_id = request.args.get("advisor_id", type=int)

    # Initialize the query for consultations
    query = Consultation.query

    # Filter consultations by year if provided
    if year:
        query = query.filter(
            db.extract(
                "year",
                Consultation.consultation_date
            ) == year
        )
    # Filter consultations by advisor_id if provided
    if advisor_id:
        query = query.filter(
            Consultation.advisor_id
            == advisor_id
        )

    # Execute the query and get the results
    consultations = (
        query
        .order_by(
            Consultation.consultation_date.desc()
        )
        .all()
    )

    workbook = Workbook()
    sheet = workbook.active

    # Load the configured organization name.
    app_settings = db.session.execute(
        db.select(Settings).order_by(Settings.id)
    ).scalars().first()

    organization_name = (
        app_settings.organization_name
        if app_settings
        else current_app.config["DEFAULT_ORGANIZATION_NAME"]
    )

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
        f"{organization_name} "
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
    # Create a valid Excel worksheet title.
    invalid_chars = '[\]:*?/\\'

    safe_organization_name = "".join(
        "_" if char in invalid_chars else char
        for char in organization_name
    )

    sheet.title = f"{safe_organization_name} {year}"[:31]

    sheet.append([
        "Anzahl",
        "Monat",
        "BeraterIn",
        "Behinderungsart (KB, GB, LB, MB, PB, SB)",
        # "GdB",
        "PLZ",
        "Thema",
        "Art des Kontakts",
        "Erstberatung",
        "Anzahl d. Folgeberatung",
        "Weitervermittlung",
        "",
        "Angehörigenberatung",
        "Informationsanfrage",
        "RS mit Begleitung",
        "RS"
    ])

    # Apply bold font to the header row
    bold_font = Font(name="Calibri", bold=True)
    for col in range(2, 17):
        sheet.cell(
            row=2,
            column=col
        ).font = bold_font

    # Set column widths for better readability
    sheet.column_dimensions["A"].width = 12 # 12 = 2,37 cm 
    sheet.column_dimensions["B"].width = 12 # 12 = 2,37 cm
    sheet.column_dimensions["C"].width = 12 # 12 = 2,37 cm
    sheet.column_dimensions["D"].width = 17 # 17 = 3,35 cm
    sheet.column_dimensions["E"].width = 15 # 15 = 2,96 cm
    sheet.column_dimensions["F"].width = 39 # 39 = 7,67 cm
    sheet.column_dimensions["G"].width = 17 # 17 = 3,35 cm
    sheet.column_dimensions["H"].width = 14 # 14 = 2,76 cm
    sheet.column_dimensions["I"].width = 16 # 16 = 3,14 cm
    sheet.column_dimensions["J"].width = 19 # 19 = 3,73 cm
    sheet.column_dimensions["K"].width = 12 # 12 = 2,37 cm
    sheet.column_dimensions["L"].width = 23 # 23 = 4,52 cm
    sheet.column_dimensions["M"].width = 21 # 21 = 4,13 cm
    sheet.column_dimensions["N"].width = 19 # 19 = 3,73 cm
    sheet.column_dimensions["O"].width = 12 # 12 = 2,37 cm

    # Append each consultation to the Excel sheet
    for index, consultation in enumerate(consultations, start=1):
        sheet.append([
            index,
            consultation.consultation_date.month,
            consultation.advisor.initials,
            consultation.disability_type,
            # consultation.gdb,
            consultation.postal_code,
            consultation.topic,
            CONTACT_TYPE_LABELS.get(consultation.contact_type, consultation.contact_type),
            yes_no(consultation.initial_consultation),
            consultation.follow_up_number,
            consultation.referral,
            "",
            yes_no(consultation.relative_consultation),
            yes_no(consultation.information_request),
            yes_no(consultation.consultation_with_companion),
            consultation.rs
        ])

    # Apply text wrapping and top vertical alignment to all cells starting from row 2
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")

    # Apply text wrapping, top vertical alignment, and center horizontal alignment to columns K, L, M, N
    for column in ["K", "L", "M", "N"]:
        for cell in sheet[column]:
            cell.alignment = Alignment(wrap_text=True, vertical="top", horizontal="center")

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
@login_required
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
            disability_type=", ".join(request.form.getlist("disability_type")),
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
@login_required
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
        consultation.disability_type = ", ".join(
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
@login_required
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