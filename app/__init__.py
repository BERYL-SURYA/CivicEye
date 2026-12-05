from flask import Flask, render_template
from config import Config

def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)

    # Register authentication routes
    from app.routes.auth import auth
    app.register_blueprint(auth)

    from app.routes.complaints import complaints
    app.register_blueprint(complaints)

    from app.routes.super_admin import super_admin
    app.register_blueprint(super_admin)
    
    # Home page
    @app.route("/")
    def home():
        return render_template("index.html")

    return app