from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from general_dependencies.security import SecuritySettings
from general_dependencies.redis_client import redis_manager

from .models import CustomeUser


class BaseRedisJWTAuthentication(BaseAuthentication):
    token_type: str = None

    def authenticate(self, request):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return None
        
        token = auth_header.split(' ')[1]
        payload = SecuritySettings.decode_token(token)

        if not payload or payload.get("type") != self.token_type:
            raise AuthenticationFailed("Not valid or user token")
        
        user_id = payload.get("user_id")

        with redis_manager.sync_conn() as redis:
            key = f"auth:{self.token_type}:{user_id}"
            stored_token = redis.client.get(key)
            if not stored_token or stored_token != token:
                raise AuthenticationFailed("Session expired or token has been revoked.")
        
            try:
                user = CustomeUser.objects.get(pk = user_id)
            except CustomeUser.DoesNotExist:
                raise AuthenticationFailed("User not found")

            if not user.is_active:
                redis.delete_session(user_id)
                raise AuthenticationFailed("This account bee deleted")
        
        return (user, token)
    

class AccessAuthentication(BaseRedisJWTAuthentication):
    token_type = "access"

class RefreshAuthentication(BaseRedisJWTAuthentication):
    token_type = "refresh"