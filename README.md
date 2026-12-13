# Notes API

A Flask API for a personal notes app. Each user registers and logs in with a JWT, then creates, reads, updates, and deletes only their own notes. The note list is paginated.

Authentication matches the JWT client from the [summative lab client apps](https://github.com/learn-co-curriculum/flask-c10-summative-lab-sessions-and-jwt-clients) (`client-with-jwt`). That client proxies API calls to `http://localhost:5555`. Passwords are hashed with Flask-Bcrypt and are never returned by the API.

## Installation

From the project root, with Python 3.8.13 or newer and Pipenv installed:

```bash
pipenv install
pipenv run python -m flask --app app db upgrade
pipenv run python seed.py
```

`pipenv install` installs the pinned dependencies. `flask db upgrade` creates the SQLite database in `instance/app.db`. `python seed.py` loads two example users and their notes. Running the seed again replaces that starter data.

On Python 3.14 and above, `server/compat.py` restores the AST node names that the pinned Werkzeug 2.2.2 and pytest 7.2.0 releases still use.

Seeded logins, both with password `password`:

| Username | Notes |
| --- | --- |
| `demo` | 12 |
| `jordan` | 4 |

Set `SECRET_KEY` and `JWT_SECRET_KEY` in the environment before using this API outside local development.

## Run

From the project root:

```bash
pipenv run python -m flask --app app run --port 5555
```

The API is then available at http://127.0.0.1:5555.

To try it with the provided JWT frontend, start that client (`npm start` in `client-with-jwt`) while this API is running on port 5555. The client stores the token and sends `Authorization: Bearer <token>` on later requests.

Run the tests with:

```bash
pipenv run python run_tests.py
```

`run_tests.py` loads the Python 3.14 compatibility shim before pytest. On Python 3.13 and earlier, `pipenv run python -m pytest` also works.

## Endpoints

Errors use this shape so the provided client can render them:

```json
{ "errors": ["What went wrong."] }
```

### Authentication

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | `/signup` | Create an account and return a JWT plus the new user. Body: `username`, `password`, `password_confirmation`. Status 201. |
| POST | `/login` | Check a username and password and return a JWT plus the user. Status 200. Invalid credentials return 401. |
| GET | `/me` | Return the user for the Bearer token. Status 200. Missing or invalid tokens return 401. |

Signup:

```json
{
  "username": "demo",
  "password": "password",
  "password_confirmation": "password"
}
```

Login and signup both respond with:

```json
{
  "token": "<jwt>",
  "user": { "id": 1, "username": "demo" }
}
```

`GET /me` responds with the user object only. Logout for this client is done in the browser by deleting the saved token. There is no server session to clear.

Usernames are 3 to 30 characters and may contain letters, numbers, and underscores. Passwords must be at least 6 characters. Usernames are unique without regard to case.

### Notes

Every note route requires `Authorization: Bearer <token>`. Notes are limited to the user identified by that token. A missing note returns 404. A note owned by someone else returns 403.

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/notes` | List the current user's notes, newest first. Query: `page` (default 1) and `per_page` (default 10, maximum 50). |
| POST | `/notes` | Create a note for the current user. Body: `title`, `content`. Status 201. |
| GET | `/notes/<id>` | Return one note when it belongs to the current user. |
| PATCH | `/notes/<id>` | Update `title`, `content`, or both on a note the current user owns. |
| DELETE | `/notes/<id>` | Delete a note the current user owns. Status 204. |

Create a note:

```json
{
  "title": "Weekly plan",
  "content": "Finish the API readme and review pagination."
}
```

`title` is required and must be 120 characters or fewer. `content` is required and must be 5000 characters or fewer.

A page of notes looks like this:

```json
{
  "page": 1,
  "per_page": 10,
  "total": 12,
  "pages": 2,
  "items": [
    {
      "id": 12,
      "title": "Weekly plan",
      "content": "Finish the API readme and review pagination.",
      "user_id": 1,
      "created_at": "2026-12-14T00:00:00",
      "updated_at": "2026-12-14T00:00:00"
    }
  ]
}
```

`demo` has 12 notes, so `GET /notes?page=2&per_page=10` returns the second page.
