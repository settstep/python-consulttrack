from app import db


class Advisor(db.Model):
    __tablename__ = "advisors"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    initials = db.Column(db.String(10), nullable=False, unique=True)
    active = db.Column(db.Boolean, default=True)
    consultations = db.relationship("Consultation", backref="advisor", lazy=True)

    def __repr__(self):
        return f"<Advisor {self.initials}>"