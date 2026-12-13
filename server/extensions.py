"""Shared Flask extensions."""

from flask import jsonify
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
bcrypt = Bcrypt()
jwt = JWTManager()


def _auth_error(message, status=401):
    return jsonify(errors=[message]), status


@jwt.unauthorized_loader
def missing_token(_reason):
    return _auth_error("Authentication required.")


@jwt.invalid_token_loader
def invalid_token(_reason):
    return _auth_error("Invalid token.")


@jwt.expired_token_loader
def expired_token(_header, _payload):
    return _auth_error("Token has expired. Please log in again.")
