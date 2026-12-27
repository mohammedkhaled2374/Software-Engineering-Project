from app.services.grading_service import grade_question

def grade_exact(expected, submitted, points=1):
    question = {
        "question_type": "short_answer",
        "correct_answer": expected,
        "points": points,
    }
    return grade_question(question, submitted)
