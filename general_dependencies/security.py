import bcrypt
import jwt
import os

from datetime import timedelta, datetime, timezone

class SecuritySettings:
    @staticmethod
    def hash_password(password: str) -> str:
        salt = bcrypt.gensalt()
        hashpass = bcrypt.hashpw(password.encode("utf-8"), salt)
        return hashpass.decode("utf-8")
    
    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            hashed_password.encode("utf-8")
        )
    
    @staticmethod
    def create_token(data: dict, expires_delta: timedelta):
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(minutes = expires_delta)
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, os.getenv("JWT_SEKRET_KEY"), os.getenv("JWT_ALGORITHM"))
    
    @classmethod
    def generate_tokens(cls, user_id: int):
        access_token = cls.create_token(
            data = {
                "user_id": user_id,
                "type":"access"
            },
            expires_delta = timedelta(minutes = os.getenv("JWT_ACCESS_TOKEN_TIME_MINUTE"))
        )
        refresh_token = cls.create_token(
            data = {
                "user_id": user_id,
                "type": "refresh"
            },
            expires_delta = timedelta(days = os.getenv("JWT_REFRESH_TOKEN_TIME_DAYS"))
        )
        return access_token, refresh_token