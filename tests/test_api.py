"""Auth, ownership, and pagination checks for the notes API."""

import pytest

from server.app import create_app
from server.config import TestConfig
from server.extensions import db
from server.models import Note, User


@pytest.fixture
def app():
    application = create_app(TestConfig)
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def signup(client, username="demo", password="password"):
    return client.post(
        "/signup",
        json={
            "username": username,
            "password": password,
            "password_confirmation": password,
        },
    )


def auth_header(response):
    token = response.get_json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_signup_returns_token_and_user(client):
    response = signup(client)
    body = response.get_json()

    assert response.status_code == 201
    assert body["user"] == {"id": 1, "username": "demo"}
    assert isinstance(body["token"], str) and body["token"]
    assert "password" not in body["user"]
    assert "_password_hash" not in body["user"]


def test_signup_rejects_mismatched_confirmation(client):
    response = client.post(
        "/signup",
        json={
            "username": "demo",
            "password": "password",
            "password_confirmation": "different",
        },
    )
    assert response.status_code == 422
    assert "Password confirmation does not match." in response.get_json()["errors"]


def test_signup_rejects_duplicate_username(client):
    signup(client, "demo")
    response = signup(client, "Demo")
    assert response.status_code == 422
    assert response.get_json()["errors"] == ["Username already taken."]


def test_login_and_me(client):
    signup(client, "demo")
    login = client.post("/login", json={"username": "demo", "password": "password"})
    body = login.get_json()

    assert login.status_code == 200
    assert body["user"]["username"] == "demo"

    me = client.get("/me", headers=auth_header(login))
    assert me.status_code == 200
    assert me.get_json() == {"id": body["user"]["id"], "username": "demo"}


def test_login_rejects_bad_password(client):
    signup(client)
    response = client.post("/login", json={"username": "demo", "password": "wrong-password"})
    assert response.status_code == 401
    assert response.get_json()["errors"] == ["Invalid username or password."]


def test_me_requires_a_token(client):
    response = client.get("/me")
    assert response.status_code == 401
    assert "errors" in response.get_json()


def test_notes_require_authentication(client):
    response = client.get("/notes")
    assert response.status_code == 401


def test_user_can_create_and_list_only_their_notes(client, app):
    demo = signup(client, "demo")
    other = signup(client, "jordan")

    created = client.post(
        "/notes",
        json={"title": "Standup", "content": "Shipped the notes API."},
        headers=auth_header(demo),
    )
    assert created.status_code == 201
    assert created.get_json()["title"] == "Standup"
    assert created.get_json()["user_id"] == demo.get_json()["user"]["id"]

    client.post(
        "/notes",
        json={"title": "Private", "content": "Jordan's note."},
        headers=auth_header(other),
    )

    listing = client.get("/notes", headers=auth_header(demo))
    body = listing.get_json()
    assert listing.status_code == 200
    assert body["total"] == 1
    assert [item["title"] for item in body["items"]] == ["Standup"]


def test_notes_index_is_paginated(client):
    demo = signup(client)
    headers = auth_header(demo)
    for number in range(1, 13):
        response = client.post(
            "/notes",
            json={"title": f"Note {number}", "content": f"Body {number}"},
            headers=headers,
        )
        assert response.status_code == 201

    page = client.get("/notes?page=2&per_page=5", headers=headers)
    body = page.get_json()
    assert page.status_code == 200
    assert body["page"] == 2
    assert body["per_page"] == 5
    assert body["total"] == 12
    assert body["pages"] == 3
    assert len(body["items"]) == 5


def test_user_cannot_read_update_or_delete_another_users_note(client):
    demo = signup(client, "demo")
    jordan = signup(client, "jordan")
    created = client.post(
        "/notes",
        json={"title": "Mine", "content": "Only demo can change this."},
        headers=auth_header(demo),
    )
    note_id = created.get_json()["id"]
    jordan_headers = auth_header(jordan)

    assert client.get(f"/notes/{note_id}", headers=jordan_headers).status_code == 403
    patched = client.patch(
        f"/notes/{note_id}",
        json={"title": "Stolen"},
        headers=jordan_headers,
    )
    assert patched.status_code == 403
    assert client.delete(f"/notes/{note_id}", headers=jordan_headers).status_code == 403

    owner_view = client.get(f"/notes/{note_id}", headers=auth_header(demo))
    assert owner_view.status_code == 200
    assert owner_view.get_json()["title"] == "Mine"


def test_owner_can_update_and_delete(client):
    demo = signup(client)
    headers = auth_header(demo)
    created = client.post(
        "/notes",
        json={"title": "Draft", "content": "First version."},
        headers=headers,
    )
    note_id = created.get_json()["id"]

    patched = client.patch(
        f"/notes/{note_id}",
        json={"content": "Revised version."},
        headers=headers,
    )
    assert patched.status_code == 200
    assert patched.get_json()["title"] == "Draft"
    assert patched.get_json()["content"] == "Revised version."

    deleted = client.delete(f"/notes/{note_id}", headers=headers)
    assert deleted.status_code == 204
    assert client.get(f"/notes/{note_id}", headers=headers).status_code == 404


def test_password_is_hashed(client, app):
    signup(client, "demo", "password")
    with app.app_context():
        user = User.query.filter_by(username="demo").one()
        assert user._password_hash != "password"
        assert user.authenticate("password")
        assert not user.authenticate("password1")
        assert Note.query.count() == 0
