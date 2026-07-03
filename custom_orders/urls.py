from django.urls import path
from . import views

app_name = 'custom_orders'

urlpatterns = [
    path('create/', views.create_order, name='create_order'),
]