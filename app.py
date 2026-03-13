from functools import wraps
from flask import Flask, render_template, redirect, url_for, request, flash, abort, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

from config import config
from models import db, User, Department, Doctor, Patient, LabTestCatalog, PatientLabRecord

# ─────────────────────────────────────────────────────────────────────────────
#  App Factory
# ─────────────────────────────────────────────────────────────────────────────
def create_app(env='default'):
    app = Flask(__name__)
    app.config.from_object(config[env])

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Register blueprints
    from routes.auth    import auth_bp
    from routes.admin   import admin_bp
    from routes.manager import manager_bp
    from routes.doctor  import doctor_bp
    from routes.lab     import lab_bp
    from routes.main    import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp,    url_prefix='/auth')
    app.register_blueprint(admin_bp,   url_prefix='/admin')
    app.register_blueprint(manager_bp, url_prefix='/manager')
    app.register_blueprint(doctor_bp,  url_prefix='/doctor')
    app.register_blueprint(lab_bp,     url_prefix='/lab')

    # Inject common template vars
    @app.context_processor
    def inject_globals():
        return {
            'now': datetime.utcnow(),
            'app_name': 'HealthCare HMS',
        }

    return app


# ─────────────────────────────────────────────────────────────────────────────
#  RBAC Decorator
# ─────────────────────────────────────────────────────────────────────────────
# role_required moved to decorators.py


# ─────────────────────────────────────────────────────────────────────────────
#  Entry Point
# ─────────────────────────────────────────────────────────────────────────────
app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
