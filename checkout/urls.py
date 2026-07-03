from django.urls import path
from . import views

app_name = 'checkout'

urlpatterns = [
    path('', views.checkout_view, name='checkout_view'),
    path('process/', views.process_checkout, name='process_checkout'),
    path('order/<int:order_id>/', views.order_success, name='order_success'),
    path('stripe-webhook/', views.stripe_webhook, name='stripe_webhook'),
]
