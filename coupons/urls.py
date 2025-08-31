from django.urls import path
from . import views

urlpatterns = [
    path('', views.coupon_list, name='coupon_list'),
    path('create/', views.create_coupon, name='create_coupon'),
    path('<int:pk>/edit/', views.edit_coupon, name='edit_coupon'),
]