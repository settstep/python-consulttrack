from flask import Flask
from app.extensions import db, migrate, babel
from app.version import VERSION
from app.models import Advisor, Consultation

def create_app():
    app = Flask(__name__)
    app.config.from_object("config")

    db.init_app(app)
    migrate.init_app(app, db)
    babel.init_app(app)

    @app.context_processor
    def inject_version():
        return {"version": VERSION}


    from app.routes.main import main_bp
    app.register_blueprint(main_bp)

    from app.routes.advisors import advisor_bp
    app.register_blueprint(advisor_bp)

    from app.routes.consultations import consultation_bp
    app.register_blueprint(consultation_bp)

    from app.models import Advisor, Consultation

    return app