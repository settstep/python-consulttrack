from app.extensions import db

# Application-wide settings model.
class Settings(db.Model):
    """
    Stores application-wide configuration settings.

    Settings are shared by all users of this installation.
    """

    __tablename__ = "settings"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    organization_name = db.Column(
        db.String(200),
        nullable=False,
        default="EUTB OAL"
    )

    def __repr__(self):
        return f"<Settings {self.organization_name}>"