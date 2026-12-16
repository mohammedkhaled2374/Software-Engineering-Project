import json
import random
from datetime import datetime, timedelta

def parse_datetime(value):
    return datetime.fromisoformat(value)

def quiz_window_state(quiz, now=None):
    now = now or datetime.utcnow()
    start = parse_datetime(quiz["availability_start"])
    end = parse_datetime(quiz["availability_end"])
    if now < start:
        return "not_started"
    if now > end:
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

def create_quiz_questions(db, quiz_id, selected_ids, available_questions, shuffle):
    allowed = {str(q["id"]) for q in available_questions}
    chosen = [str(qid) for qid in selected_ids if str(qid) in allowed]
    if not chosen:
        chosen = [str(q["id"]) for q in available_questions]
    if shuffle:
        random.shuffle(chosen)
    for position, question_id in enumerate(chosen, start=1):
        db.execute(
            "INSERT INTO quiz_questions(quiz_id,question_id,position) VALUES(?,?,?)",
            (quiz_id, int(question_id), position)
        )
