from django.urls import path
from . import views

urlpatterns = [
    path('products/', views.MockProductView.as_view(), name='products_list'),
    path('products/<int:pk>/', views.MockProductView.as_view(), name='products_detail'),
    path('setdata/', views.SystemSetupView.as_view(), name = "set_data")
]