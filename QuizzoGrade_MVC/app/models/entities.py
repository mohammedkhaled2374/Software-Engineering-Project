from dataclasses import dataclass

@dataclass
class User:
    id: int
    name: str
    email: str
    role: str

@dataclass
class Course:
    id: int
    title: str
    description: str
    join_code: str
    instructor_id: int

@dataclass
class Question:
    id: int
    course_id: int
    question_text: str
    question_type: str
    options: list
    correct_answer: str
    points: float
