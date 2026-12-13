"""CRUD routes for notes owned by the authenticated user."""

from flask import request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restful import Resource

from server.extensions import db
from server.models import Note, User
from server.routes.validation import error, json_body, validate_note
from server.schemas import note_schema, notes_schema


def _owner():
    user = db.session.get(User, int(get_jwt_identity()))
    if user is None:
        return None
    return user


def _owned_note(user, note_id):
    """Return (note, error_response).

    A missing id is 404. An id that belongs to someone else is 403 so the
    caller can tell the record exists but is not theirs.
    """
    note = db.session.get(Note, note_id)
    if note is None:
        return None, error("Note not found.", 404)
    if note.user_id != user.id:
        return None, error("You can only access your own notes.", 403)
    return note, None


def _page_args():
    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=10, type=int)
    if not page or page < 1:
        page = 1
    if not per_page or per_page < 1:
        per_page = 10
    return page, min(per_page, 50)


class NoteList(Resource):
    method_decorators = [jwt_required()]

    def get(self):
        user = _owner()
        if user is None:
            return error("User not found.", 401)

        page, per_page = _page_args()
        pagination = (
            Note.query.filter_by(user_id=user.id)
            .order_by(Note.created_at.desc(), Note.id.desc())
            .paginate(page=page, per_page=per_page, error_out=False)
        )
        return {
            "page": pagination.page,
            "per_page": per_page,
            "total": pagination.total,
            "pages": pagination.pages,
            "items": notes_schema.dump(pagination.items),
        }, 200

    def post(self):
        user = _owner()
        if user is None:
            return error("User not found.", 401)

        fields, errors = validate_note(json_body(), partial=False)
        if errors:
            return error(errors, 422)

        note = Note(user_id=user.id, **fields)
        db.session.add(note)
        db.session.commit()
        return note_schema.dump(note), 201


class NoteItem(Resource):
    method_decorators = [jwt_required()]

    def get(self, note_id):
        user = _owner()
        if user is None:
            return error("User not found.", 401)
        note, failure = _owned_note(user, note_id)
        if failure:
            return failure
        return note_schema.dump(note), 200

    def patch(self, note_id):
        user = _owner()
        if user is None:
            return error("User not found.", 401)
        note, failure = _owned_note(user, note_id)
        if failure:
            return failure

        fields, errors = validate_note(json_body(), partial=True)
        if errors:
            return error(errors, 422)

        for key, value in fields.items():
            setattr(note, key, value)
        note.touch()
        db.session.commit()
        return note_schema.dump(note), 200

    def delete(self, note_id):
        user = _owner()
        if user is None:
            return error("User not found.", 401)
        note, failure = _owned_note(user, note_id)
        if failure:
            return failure

        db.session.delete(note)
        db.session.commit()
        return "", 204
