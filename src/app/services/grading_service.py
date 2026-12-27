import json
import re

def normalize(value):
    return re.sub(r"\s+", " ", (value or "").strip()).casefold()

def grade_question(question, submitted):
    kind = question["question_type"]
    expected = question["correct_answer"]
    if kind == "multiple_select":
        try:
            expected_values = json.loads(expected)
        except (TypeError, ValueError):
            expected_values = [x.strip() for x in expected.split(",") if x.strip()]
        if isinstance(submitted, str):
            try:
                submitted_values = json.loads(submitted)
            except (TypeError, ValueError):
                submitted_values = [x.strip() for x in submitted.split(",") if x.strip()]
        else:
            submitted_values = submitted or []
        correct = {normalize(x) for x in expected_values}
        actual = {normalize(x) for x in submitted_values}
        return float(question["points"]) if correct == actual else 0.0
    if kind == "mcq":
        return float(question["points"]) if normalize(submitted) == normalize(expected) else 0.0
    if kind == "true_false":
        return float(question["points"]) if normalize(submitted) == normalize(expected) else 0.0
    if kind == "short_answer" and expected.startswith("regex:"):
        import regex
        try:
            return float(question["points"]) if submitted.strip() and regex.fullmatch(expected[6:], submitted.strip(), timeout=0.05) else 0.0
        except (regex.error, TimeoutError):
            return 0.0
    # Short answers use exact normalized matching in this implementation.
    return float(question["points"]) if normalize(submitted) == normalize(expected) else 0.0
