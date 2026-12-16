from werkzeug.security import check_password_hash, generate_password_hash
from app.repositories.user_repository import UserRepository

class AuthService:
    @staticmethod
    def authenticate(email, password):
        user = UserRepository.find_by_email(email)
        if user and check_password_hash(user["password_hash"], password):
            return user
        return None

    @staticmethod
    def hash_password(password):
        return generate_password_hash(password)
