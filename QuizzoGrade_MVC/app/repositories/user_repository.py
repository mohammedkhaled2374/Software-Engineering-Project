from app.repositories.database import get_db

class UserRepository:
    @staticmethod
    def find_by_email(email):
        return get_db().execute(
            "SELECT * FROM users WHERE email = ? COLLATE NOCASE", (email.strip(),)
        ).fetchone()

    @staticmethod
    def create(name, email, password_hash, role):
        db = get_db()
        cur = db.execute(
            "INSERT INTO users(name,email,password_hash,role) VALUES(?,?,?,?)",
            (name.strip(), email.strip().lower(), password_hash, role)
        )
        db.commit()
        return cur.lastrowid
