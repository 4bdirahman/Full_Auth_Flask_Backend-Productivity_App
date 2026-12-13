"""Application configuration."""

import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
_database_file = os.path.join(INSTANCE_DIR, "app.db").replace("\\", "/")


def sqlite_path(uri):
    """Return the filesystem path for a sqlite URI, or None for memory databases."""
    prefix = "sqlite:///"
    if not isinstance(uri, str) or not uri.startswith(prefix):
        return None
    path = uri[len(prefix) :]
    if not path or path == ":memory:" or path.startswith(":"):
        return None
    return path


class Config:
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{_database_file}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-before-deploy")
    JWT_SECRET_KEY = os.environ.get(
        "JWT_SECRET_KEY", "dev-jwt-secret-key-change-before-deploy"
    )
    # Identity is stored as a string so tokens stay valid across flask-jwt-extended 4.x.
    JWT_IDENTITY_CLAIM = "sub"


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    SECRET_KEY = "test-secret-key-at-least-32-bytes"
    JWT_SECRET_KEY = "test-jwt-secret-key-at-least-32b"
