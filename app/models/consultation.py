from app.extensions import db


class Consultation(db.Model):
    __tablename__ = "consultations"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    consultation_date = db.Column(
        db.Date,
        nullable=False
    )

    advisor_id = db.Column(
        db.Integer,
        db.ForeignKey("advisors.id"),
        nullable=False
    )

    postal_code = db.Column(
        db.String(10),
        nullable=False
    )

    disability_type = db.Column(
        db.String(50),
        nullable=True
    )

    topic = db.Column(
        db.Text,
        nullable=False
    )

    contact_type = db.Column(
        db.String(20),
        nullable=False
    )

    initial_consultation = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    follow_up_number = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    referral = db.Column(
        db.Text
    )

    relative_consultation = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    information_request = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    consultation_with_companion = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    rs = db.Column(
        db.String(100)
    )

    gdb = db.Column(
        db.Integer,
        nullable=True
    )