"""Request checks shared by the auth and note resources."""

import re

USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_]{3,30}$")


def error(messages, status):
    if isinstance(messages, str):
        messages = [messages]
    return {"errors": messages}, status


def json_body():
    from flask import request

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None
    return data


def validate_signup(data):
    """Return (username, password, errors) for a signup payload."""
    if data is None:
        return None, None, ["Request body must be a JSON object."]

    username = data.get("username")
    password = data.get("password")
    confirmation = data.get("password_confirmation")
    errors = []

    if not isinstance(username, str) or not USERNAME_PATTERN.match(username.strip()):
        errors.append(
            "Username must be 3 to 30 characters and use only letters, numbers, and underscores."
        )
    else:
        username = username.strip()

    if not isinstance(password, str) or len(password) < 6:
        errors.append("Password must be at least 6 characters.")
    if password != confirmation:
        errors.append("Password confirmation does not match.")

    return username if not errors else None, password, errors


def validate_login(data):
    if data is None:
        return None, None, ["Request body must be a JSON object."]

    username = data.get("username")
    password = data.get("password")
    errors = []
    if not isinstance(username, str) or not username.strip():
        errors.append("Username is required.")
    if not isinstance(password, str) or not password:
        errors.append("Password is required.")
    if errors:
        return None, None, errors
    return username.strip(), password, []


def validate_note(data, partial=False):
    """Return (fields, errors) for creating or updating a note."""
    if data is None:
        return None, ["Request body must be a JSON object."]

    fields = {}
    errors = []

    if not partial or "title" in data:
        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            errors.append("Title is required.")
        elif len(title.strip()) > 120:
            errors.append("Title must be 120 characters or fewer.")
        else:
            fields["title"] = title.strip()

    if not partial or "content" in data:
        content = data.get("content")
        if not isinstance(content, str) or not content.strip():
            errors.append("Content is required.")
        elif len(content.strip()) > 5000:
            errors.append("Content must be 5000 characters or fewer.")
        else:
            fields["content"] = content.strip()

    if partial and "title" not in data and "content" not in data:
        errors.append("Provide a title or content to update.")

    return fields, errors
