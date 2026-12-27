import bcrypt
from werkzeug.security import check_password_hash
from app.repositories.user_repository import UserRepository
from app.repositories.database import get_db

class AuthService:
    @staticmethod
    def authenticate(email, password):
        user = UserRepository.find_by_email(email)
        if not user or len(password.encode()) > 72:
            return None
        old = user["password_hash"]
        if old.startswith("$2"):
            return user if bcrypt.checkpw(password.encode(), old.encode()) else None
        if check_password_hash(old, password):
            db = get_db()
            db.execute("UPDATE users SET password_hash=? WHERE id=?",
                       (AuthService.hash_password(password), user["id"]))
            db.commit()
            return user

    @staticmethod
    def hash_password(password):
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt(12)).decode()
