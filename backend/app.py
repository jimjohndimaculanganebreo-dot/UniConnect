import os
from flask import Flask, redirect, url_for
from backend.routes.auth import auth_bp
from backend.routes.home import home_bp



def create_app():
    # Fix paths for Frontend folders
    basedir = os.path.abspath(os.path.dirname(__file__))
    project_root = os.path.dirname(basedir)
    template_dir = os.path.join(project_root, 'frontend', 'templates')
    static_dir = os.path.join(project_root, 'frontend', 'static')

    app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
    app.secret_key = 'uniconnect_secret_key'

    # Register Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(home_bp)
    from backend.routes.staff import staff_bp
    app.register_blueprint(staff_bp)

    @app.route('/')
    def index():
        return redirect(url_for('auth.login'))

    return app