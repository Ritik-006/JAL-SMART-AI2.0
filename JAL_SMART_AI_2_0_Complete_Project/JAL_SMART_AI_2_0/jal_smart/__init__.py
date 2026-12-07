import os
from flask import Flask
from flask_cors import CORS
from .db import init_db
from .routes import bp

def create_app():
    app=Flask(__name__)
    app.config["SECRET_KEY"]=os.environ.get("JAL_SECRET_KEY","development-only-change-me")
    app.config["MAX_CONTENT_LENGTH"]=8*1024*1024
    app.config["UPLOAD_FOLDER"]=os.path.join(os.path.dirname(os.path.dirname(__file__)),"uploads")
    CORS(app)
    os.makedirs(app.config["UPLOAD_FOLDER"],exist_ok=True)
    init_db(app)
    app.register_blueprint(bp)
    return app
