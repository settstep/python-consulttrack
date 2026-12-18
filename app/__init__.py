from flask import Flask, request, session
from app.extensions import db, migrate, babel
from app.version import VERSION
from app.models import Advisor, Consultation

def create_app():
    app = Flask(__name__)
    app.config.from_object("config")

    db.init_app(app)
    migrate.init_app(app, db)
    def get_locale():
        language = request.args.get("language", "").lower()
        if language in ("de", "en"):
            session.permanent = True
            session["language"] = language
            return language
        return session.get("language", "de")
    
    babel.init_app(app, locale_selector=get_locale)

    @app.context_processor
    def inject_version():
        return {"version": VERSION}


    from app.routes.main import main_bp
    app.register_blueprint(main_bp)

    from app.routes.advisors import advisor_bp
    app.register_blueprint(advisor_bp)

    from app.routes.consultations import consultation_bp
    app.register_blueprint(consultation_bp)

    from app.routes.settings import settings_bp
    app.register_blueprint(settings_bp)

    from app.models import Advisor, Consultation

    return app