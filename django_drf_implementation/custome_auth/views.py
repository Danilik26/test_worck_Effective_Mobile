import os

from datetime import timedelta

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import RegistrationSerialiser, UserSerializer
from .models import CustomeUser
from .custome_auth_drf import RefreshAuthentication

from general_dependencies.redis_client import redis_manager
from general_dependencies.security import SecuritySettings
# Create your views here.


class RegistrationUser(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        seriz = RegistrationSerialiser(data = request.data)
        if seriz.is_valid():
            seriz.save()
            return Response(data = seriz.data, status = status.HTTP_201_CREATED)
        return Response(seriz.errors, status = status.HTTP_400_BAD_REQUEST)


class UserWorckView(APIView):
    def get(self, request):
        if not request.user:
            return Response(status = status.HTTP_401_UNAUTHORIZED)
        seriz = UserSerializer(request.user)
        return Response(data = seriz.data, status = status.HTTP_200_OK)

    def patch(self, request):
        user = request.user
        seriz = UserSerializer(user, data = request.data, partial = True)
        if seriz.is_valid():
            seriz.save()
            return Response(seriz.data, status = status.HTTP_205_RESET_CONTENT)
        return Response(seriz.errors, status = status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request):
        user = request.user
        user.is_active = False
        user.save()
        with redis_manager.sync_conn() as redis:
            redis.delete_session(user.pk)
        return Response(status = status.HTTP_204_NO_CONTENT)


class LoginUser(APIView):

    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")

        user = CustomeUser.objects.filter(email = email).first()

        if not user or not user.verify_password(password):
            return Response({"detail":"Incorrect email or password"}, status = status.HTTP_401_UNAUTHORIZED)
        
        if not user.is_active:
            return Response({"detail":"Accout deactivate"}, status = status.HTTP_403_FORBIDDEN)
        
        access, refresh = SecuritySettings.generate_tokens(user.pk)

        with redis_manager.sync_conn() as redis:
            exp_access = timedelta(minutes = int((os.getenv("JWT_ACCESS_TOKEN_TIME_MINUTE"))))
            exp_refresh = timedelta(days = int((os.getenv("JWT_REFRESH_TOKEN_TIME_DAYS"))))
            redis.set_session(user.pk, access, exp = exp_access)
            redis.client.set(f"auth:refresh:{user.pk}", refresh, ex = exp_refresh)
        
        return Response({
            "access":access,
            "refresh": refresh,
            "user_id": user.pk
        })
    

class TokenRefresfView(APIView):
    authentication_classes = [RefreshAuthentication]

    def post(self, request):
        user_id = request.user.pk

        new_access, new_refresh = SecuritySettings.generate_tokens(user_id)

        with redis_manager.sync_conn() as redis:
            exp_access = timedelta(minutes = int((os.getenv("JWT_ACCESS_TOKEN_TIME_MINUTE"))))
            exp_refresh = timedelta(days = int((os.getenv("JWT_REFRESH_TOKEN_TIME_DAYS"))))
            redis.set_session(user_id, new_access, ex = exp_access)
            redis.client.set(f"auth:refresh:{user_id}", new_refresh, ex = exp_refresh)

        return Response({
            "new_access": new_access,
            "new_refresh": new_refresh,
            "user_id": user_id
        })
    

class LogoutView(APIView):

    def post(self, request):
        user_id = request.user.pk

        try:
            with redis_manager.sync_conn() as redis:
                redis.delete_session(user_id)
            return Response(
                {"detail": "Session delete"}
            ) 
        except Exception as e:
            return Response(
                {"deteil": "Error from delete session", "error": str(e)}
            )