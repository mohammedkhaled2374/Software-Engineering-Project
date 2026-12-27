
import json
import random
from datetime import datetime


def parse_datetime(value):
    return datetime.fromisoformat(value)


def quiz_window_state(quiz, now=None):
    now = now or datetime.utcnow()

    start = parse_datetime(quiz["availability_start"])
    end = parse_datetime(quiz["availability_end"])

    if now < start:
        return "not_started"

    if now >= end:
        return "closed"

    return "open"


def build_question_options(question):
    try:
        options = json.loads(question["options_json"] or "[]")
    except (TypeError, ValueError):
        options = []

    if question["question_type"] == "true_false" and not options:
        options = ["True", "False"]

    return options


def create_quiz_questions(
    db, quiz_id, selected_ids, available_questions, shuffle
):
    allowed = {str(q["id"]) for q in available_questions}

    chosen = [
        str(qid) for qid in selected_ids
        if str(qid) in allowed
    ]

    if not chosen:
        chosen = [str(q["id"]) for q in available_questions]

    if shuffle:
        random.shuffle(chosen)

    for position, question_id in enumerate(chosen, start=1):
        db.execute(
            """
            INSERT INTO quiz_questions
            (quiz_id, question_id, position)
            VALUES (?, ?, ?)
            """,
            (quiz_id, int(question_id), position)
        )


def get_attempt_questions(
    db,
    attempt_id,
    quiz_id,
    shuffle_questions=True,
    shuffle_options=True
):
    """
    Generate and save question and option order
    for one student attempt.

    Refreshing the page will not change the order.
    """

    questions = db.execute(
        """
        SELECT q.*
        FROM questions q
        JOIN quiz_questions qq
            ON qq.question_id = q.id
        WHERE qq.quiz_id = ?
        ORDER BY qq.position
        """,
        (quiz_id,)
    ).fetchall()

    saved_order = db.execute(
        """
        SELECT question_id
        FROM attempt_question_order
        WHERE attempt_id = ?
        ORDER BY position
        """,
        (attempt_id,)
    ).fetchall()

    # Generate order only on the first request.
    if not saved_order:

        question_ids = [q["id"] for q in questions]

        if shuffle_questions:
            random.shuffle(question_ids)

        for position, question_id in enumerate(
            question_ids, start=1
        ):
            db.execute(
                """
                INSERT INTO attempt_question_order
                (attempt_id, question_id, position)
                VALUES (?, ?, ?)
                """,
                (attempt_id, question_id, position)
            )

            question = next(
                q for q in questions if q["id"] == question_id
            )

            options = build_question_options(question)

            if shuffle_options:
                random.shuffle(options)

            db.execute(
                """
                INSERT INTO attempt_question_options
                (attempt_id, question_id, options_json)
                VALUES (?, ?, ?)
                """,
                (
                    attempt_id,
                    question_id,
                    json.dumps(options)
                )
            )

        db.commit()

        saved_order = db.execute(
            """
            SELECT question_id
            FROM attempt_question_order
            WHERE attempt_id = ?
            ORDER BY position
            """,
            (attempt_id,)
        ).fetchall()

    # Load saved option order.
    saved_options = db.execute(
        """
        SELECT question_id, options_json
        FROM attempt_question_options
        WHERE attempt_id = ?
        """,
        (attempt_id,)
    ).fetchall()

    options_map = {
        row["question_id"]: json.loads(row["options_json"])
        for row in saved_options
    }

    questions_map = {
        q["id"]: q for q in questions
    }

    result = []

    for row in saved_order:
        question_id = row["question_id"]

        question = questions_map.get(question_id)

        if question is None:
            continue

        item = dict(question)

        item["options"] = options_map.get(
            question_id,
            build_question_options(question)
        )

        result.append(item)

    return result
