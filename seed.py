"""Create example users and notes.

Run from the project root after migrating:

    pipenv run python seed.py

Running the seed again replaces the starter data. Passwords are hashed
before they are stored. The printed usernames all use the password
``password``.
"""

from faker import Faker
from sqlalchemy import inspect

from server.app import app
from server.extensions import db
from server.models import Note, User

SEED_USERS = (
    ("demo", 12),
    ("jordan", 4),
)
SEED_PASSWORD = "password"


def clear_and_seed():
    fake = Faker()
    Faker.seed(14)

    Note.query.delete()
    User.query.delete()

    counts = {"users": 0, "notes": 0}
    for username, note_count in SEED_USERS:
        user = User(username=username)
        user.password = SEED_PASSWORD
        db.session.add(user)
        db.session.flush()
        for _ in range(note_count):
            db.session.add(
                Note(
                    title=fake.sentence(nb_words=4).rstrip("."),
                    content=fake.paragraph(nb_sentences=3),
                    user_id=user.id,
                )
            )
        counts["users"] += 1
        counts["notes"] += note_count

    db.session.commit()
    return counts


def main():
    with app.app_context():
        table_names = inspect(db.engine).get_table_names()
        if "users" not in table_names or "notes" not in table_names:
            raise SystemExit(
                "Database tables are missing. From the project root, run: "
                "pipenv run python -m flask --app app db upgrade"
            )
        counts = clear_and_seed()
        print(
            "Seeded {users} users and {notes} notes. "
            "Log in as demo or jordan with password 'password'.".format(**counts)
        )


if __name__ == "__main__":
    main()
