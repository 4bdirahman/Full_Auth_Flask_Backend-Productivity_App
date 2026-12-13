"""Flask application factory."""

import os

import server.compat  # noqa: F401  # must run before Flask/Werkzeug import

from flask import Flask
from flask_migrate import Migrate
from flask_restful import Api

from server.config import Config, sqlite_path
from server.extensions import bcrypt, db, jwt
from server.routes.auth import Login, Me, Signup
from server.routes.notes import NoteItem, NoteList


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.json.sort_keys = False

    database_path = sqlite_path(app.config.get("SQLALCHEMY_DATABASE_URI", ""))
    if database_path:
        folder = os.path.dirname(database_path)
        if folder:
            os.makedirs(folder, exist_ok=True)

    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)
    if not app.config.get("TESTING"):
        Migrate(app, db)

    api = Api(app)
    api.add_resource(Signup, "/signup")
    api.add_resource(Login, "/login")
    api.add_resource(Me, "/me")
    api.add_resource(NoteList, "/notes")
    api.add_resource(NoteItem, "/notes/<int:note_id>")

    @app.get("/")
    def index():
        return {
            "name": "Notes API",
            "auth": "JWT Bearer token",
            "endpoints": [
                "POST /signup",
                "POST /login",
                "GET /me",
                "GET /notes",
                "POST /notes",
                "GET /notes/<id>",
                "PATCH /notes/<id>",
                "DELETE /notes/<id>",
            ],
        }

    return app


app = create_app()
