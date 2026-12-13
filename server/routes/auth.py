"""Registration, login, and current-user routes for the JWT client."""

from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from flask_restful import Resource
from sqlalchemy import func

from server.extensions import db
from server.models import User
from server.routes.validation import error, json_body, validate_login, validate_signup
from server.schemas import user_schema


def _token_response(user, status):
    token = create_access_token(identity=str(user.id))
    return {"token": token, "user": user_schema.dump(user)}, status


class Signup(Resource):
    def post(self):
        username, password, errors = validate_signup(json_body())
        if errors:
            return error(errors, 422)

        taken = User.query.filter(func.lower(User.username) == username.lower()).first()
        if taken:
            return error("Username already taken.", 422)

        user = User(username=username)
        user.password = password
        db.session.add(user)
        db.session.commit()
        return _token_response(user, 201)


class Login(Resource):
    def post(self):
        username, password, errors = validate_login(json_body())
        if errors:
            return error(errors, 422)

        user = User.query.filter(func.lower(User.username) == username.lower()).first()
        if user is None or not user.authenticate(password):
            return error("Invalid username or password.", 401)

        return _token_response(user, 200)


class Me(Resource):
    method_decorators = [jwt_required()]

    def get(self):
        user = db.session.get(User, int(get_jwt_identity()))
        if user is None:
            return error("User not found.", 401)
        return user_schema.dump(user), 200
