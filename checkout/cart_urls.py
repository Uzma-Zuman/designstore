from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('', views.cart_view, name='cart_view'),
    path('add/<int:design_id>/', views.cart_add, name='cart_add'),
    path('remove/<int:design_id>/', views.cart_remove, name='cart_remove'),
]
