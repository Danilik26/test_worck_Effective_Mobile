from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

from custome_auth.permissions import check_access
from custome_auth.models import Permission
from custome_auth.serializers import PermissionSerializer

# Create your views here.

class PermissionAdminView(APIView):
    # Указываем ресурс для декоратора
    resource_name = "permissions"
    
    @check_access(action='view')
    def get(self, request):
        """Просмотр всех существующих правил"""
        permissions = Permission.objects.all()
        # Можно добавить фильтрацию по роли или ресурсу через query_params
        role_id = request.query_params.get('role_id')
        if role_id:
            permissions = permissions.filter(role_id=role_id)
            
        serializer = PermissionSerializer(permissions, many=True)
        return Response(serializer.data)

    @check_access(action='create')
    def post(self, request):
        """Создание нового правила доступа"""
        serializer = PermissionSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PermissionDetailAdminView(APIView):
    resource_name = "permissions"

    @check_access(action='edit')
    def patch(self, request, pk):
        """Изменение конкретного правила"""
        permission = get_object_or_404(Permission, pk=pk)
        serializer = PermissionSerializer(permission, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @check_access(action='delete')
    def delete(self, request, pk):
        """Удаление правила"""
        permission = get_object_or_404(Permission, pk=pk)
        permission.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)