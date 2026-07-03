from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # Access Denied
    path('access-denied/', views.access_denied, name='access_denied'),

    # Auth
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # Email Verification
    path('verify-email/<int:user_id>/<str:token>/', views.verify_email, name='verify_email'),

    # Password Reset
    path('password-reset/', views.password_reset, name='password_reset'),
    path('password-reset/done/', views.password_reset_done, name='password_reset_done'),
    path('password-reset/<int:user_id>/<str:token>/', views.password_reset_confirm, name='password_reset_confirm'),
    path('password-reset/complete/', views.password_reset_complete, name='password_reset_complete'),

    # Profile & Password
    path('profile/', views.profile_update, name='profile_update'),
    path('password-change/', views.password_change, name='password_change'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    path('notification-prefs/', views.save_notification_prefs, name='save_notification_prefs'),
    path('notifications/', views.notification_list, name='notification_list'),
    path('notifications/data/', views.notification_data, name='notification_data'),
    path('notifications/mark/<int:notif_id>/', views.mark_notification_read, name='mark_notification_read'),

    # Subscription
    path('subscription/', views.subscription_plans, name='subscription_plans'),
    path('subscription/<int:plan_id>/', views.subscription_create, name='subscription_create'),
    path('subscription/cancel/', views.subscription_cancel, name='subscription_cancel_user'),
    path('subscription/history/', views.subscription_history, name='subscription_history'),
]
