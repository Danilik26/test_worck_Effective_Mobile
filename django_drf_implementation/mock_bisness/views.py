from rest_framework.views import APIView
from rest_framework.response import Response
from custome_auth.permissions import check_access
from rest_framework import status

from custome_auth.models import Role, Permission, CustomeUser

from .models import Product

# Create your views here.
class MockProductView(APIView):
    model = Product

    @check_access(action = "view")
    def get(self, request):
        return Response({"data": "Mock resource content"})

    @check_access(action='edit')
    def patch(self, request, pk):
        return Response({"status": "updated"})
    

class SystemSetupView(APIView):
    # Разрешаем доступ всем, чтобы можно было инициализировать базу
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        # 1. Создаем роли
        admin_role, _ = Role.objects.get_or_create(role_name="Admin")
        user_role, _ = Role.objects.get_or_create(role_name="User")

        # 2. Создаем админа
        admin_user, created_admin = CustomeUser.objects.get_or_create(
            email="admin@example.com",
            defaults={
                "username": "superadmin",
                "password": "adminpassword123", # В идеале хешировать через SecuritySettings
                "role": admin_role
            }
        )
        if created_admin:
            admin_user.set_password()
            admin_user.save()

        # 3. Создаем обычного юзера
        test_user, created_user = CustomeUser.objects.get_or_create(
            email="user@example.com",
            defaults={
                "username": "testuser",
                "password": "userpassword123",
                "role": user_role
            }
        )
        if created_user:
            test_user.set_password()
            test_user.save()

        # 4. Создаем базовое разрешение (например, юзер может смотреть продукты)
        Permission.objects.get_or_create(
            role=user_role,
            resource="product",
            action="view"
        )

        return Response({
            "message": "System initialized successfully",
            "test_accounts": {
                "admin": {
                    "email": "admin@example.com",
                    "password": "adminpassword123",
                    "role": "Admin"
                },
                "user": {
                    "email": "user@example.com",
                    "password": "userpassword123",
                    "role": "User (has 'view' permission on 'product')"
                }
            }
        }, status=status.HTTP_201_CREATED)