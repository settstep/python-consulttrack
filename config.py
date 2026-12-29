import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

SQLALCHEMY_DATABASE_URI = \
    f"sqlite:///{os.path.join(BASE_DIR, 'consulttrack.db')}"

SQLALCHEMY_TRACK_MODIFICATIONS = False

SECRET_KEY = os.environ.get("CONSULTTRACK_SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("CONSULTTRACK_SECRET_KEY is required")

HOST = "0.0.0.0"
PORT = 8087
DEBUG = False

BABEL_DEFAULT_LOCALE = "de"
BABEL_DEFAULT_TIMEZONE = "Europe/Berlin"
BABEL_TRANSLATION_DIRECTORIES = "translations"

DEFAULT_ORGANIZATION_NAME = "Organization"

BACKUP_RETENTION_DAYS = 30
BACKUP_DIRECTORY = os.getenv(
    "CONSULTTRACK_BACKUP_DIR"
)

PERMANENT_SESSION_LIFETIME = timedelta(days=365)


SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_SECURE = os.getenv("CONSULTTRACK_COOKIE_SECURE", "false").lower() == "true"