import sqlite3
from pathlib import Path
from flask import current_app, g


def get_db():
    if "db" not in g:
        db_path = current_app.config["DATABASE"]
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row

        g.db.execute("PRAGMA foreign_keys = ON")
        g.db.execute("PRAGMA busy_timeout = 5000")

    return g.db


def close_db(_error=None):
    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db(database_path):
    Path(database_path).parent.mkdir(parents=True, exist_ok=True)

    db = sqlite3.connect(database_path)
    db.execute("PRAGMA foreign_keys = ON")

    schema = (
        Path(__file__).resolve().parents[2]
        / "database"
        / "schema.sql"
    )

    db.executescript(schema.read_text(encoding="utf-8"))

    # Migration: add shuffle setting to existing quizzes.
    
    quiz_columns = {
        row[1]
        for row in db.execute(
            "PRAGMA table_info(quizzes)"
        ).fetchall()
    }


    if "shuffle_questions" not in quiz_columns:
        db.execute("""
            ALTER TABLE quizzes
            ADD COLUMN shuffle_questions INTEGER NOT NULL DEFAULT 0
        """)

    # FR-12: configurable feedback release.
    if "feedback_policy" not in quiz_columns:
        db.execute("""
            ALTER TABLE quizzes
            ADD COLUMN feedback_policy TEXT NOT NULL DEFAULT 'after_close'
        """)

    if "feedback_released" not in quiz_columns:
        db.execute("""
            ALTER TABLE quizzes
            ADD COLUMN feedback_released INTEGER NOT NULL DEFAULT 0
        """)

    # Save question order for every student attempt.
    db.execute("""
        CREATE TABLE IF NOT EXISTS attempt_question_order (
            attempt_id INTEGER NOT NULL,
            question_id INTEGER NOT NULL,
            position INTEGER NOT NULL,
            PRIMARY KEY (attempt_id, question_id),
            UNIQUE (attempt_id, position),
            FOREIGN KEY (attempt_id)
                REFERENCES attempts(id) ON DELETE CASCADE,
            FOREIGN KEY (question_id)
                REFERENCES questions(id) ON DELETE CASCADE
        )
    """)

    # Save option order for every question in an attempt.
    db.execute("""
        CREATE TABLE IF NOT EXISTS attempt_question_options (
            attempt_id INTEGER NOT NULL,
            question_id INTEGER NOT NULL,
            options_json TEXT NOT NULL,
            PRIMARY KEY (attempt_id, question_id),
            FOREIGN KEY (attempt_id)
                REFERENCES attempts(id) ON DELETE CASCADE,
            FOREIGN KEY (question_id)
                REFERENCES questions(id) ON DELETE CASCADE
        )
    """)

    db.commit()
    db.close()
