from django.urls import path
from . import views

urlpatterns = [
    path('admin/permissions/', views.PermissionAdminView.as_view(), name='admin_perms'),
    path('admin/permissions/<int:pk>/', views.PermissionDetailAdminView.as_view(), name='admin_perms_detail'),
]