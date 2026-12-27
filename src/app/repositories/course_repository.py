from app.repositories.database import get_db

class CourseRepository:
    @staticmethod
    def list_for_instructor(user_id):
        return get_db().execute(
            "SELECT * FROM courses WHERE instructor_id=? ORDER BY id DESC", (user_id,)
        ).fetchall()

    @staticmethod
    def list_for_student(user_id):
        return get_db().execute(
            "SELECT c.* FROM courses c JOIN enrollments e ON e.course_id=c.id "
            "WHERE e.student_id=? ORDER BY c.id DESC", (user_id,)
        ).fetchall()

    @staticmethod
    def get_by_join_code(code):
        return get_db().execute(
            "SELECT * FROM courses WHERE join_code=? COLLATE NOCASE", (code.strip(),)
        ).fetchone()
