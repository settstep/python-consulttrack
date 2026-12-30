from flask import Flask, request, session, render_template
from app.extensions import db, migrate, babel, login_manager, csrf
from app.version import VERSION
from app.models import Advisor, Consultation


def create_app():
    app = Flask(__name__)
    app.config.from_object("config")

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    csrf.init_app(app)
    # Load the current user from the database.
    @login_manager.user_loader
    def load_user(user_id):
        from app.models import User
        try:
            return db.session.get(User, int(user_id))
        except (ValueError, TypeError):
            return None
        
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

    from app.routes.auth import auth_bp
    app.register_blueprint(auth_bp)

    from app.routes.account import account_bp
    app.register_blueprint(account_bp)  

    from app.routes.users import users_bp
    app.register_blueprint(users_bp)

    from app.models import Advisor, Consultation

    from app.extensions import limiter
    limiter.init_app(app)

    # Display a localized error page when a rate limit is exceeded.
    @app.errorhandler(429)
    def ratelimit_handler(error):
        return render_template("429.html"), 429

    return app