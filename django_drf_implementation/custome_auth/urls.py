from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.RegistrationUser.as_view(), name='register'),
    path('login/', views.LoginUser.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('refresh/', views.TokenRefreshView.as_view(), name='token_refresh'),
    path('user/me/', views.UserWorkView.as_view(), name='user_profile'),
]