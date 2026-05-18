from flask import Flask
from flask_cors import CORS
from pymongo import MongoClient

client = None

def get_db():
    global client
    if client is None:
        client = MongoClient("mongodb://localhost:27017/")
    return client["jobpakka"]


def create_app():
    app = Flask(__name__)

    # Enable CORS
    CORS(app, resources={r"/*": {"origins": "*"}})

    # Register Blueprints
    from app.routes.auth import auth_bp
    from app.routes.resume import resume_bp
    from app.routes.analyzer import analyzer_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(resume_bp, url_prefix="/resume")
    app.register_blueprint(analyzer_bp, url_prefix="/analyzer")

    @app.route("/")
    def home():
        return "Backend running 🚀"

    return app