from django.urls import path
from . import views

app_name = 'subscription'

urlpatterns = [
    path('plans/', views.plan_list, name='plans'),
    path('plans/<slug:plan_slug>/', views.subscribe, name='subscribe'),
    path('cancel/', views.cancel_subscription, name='cancel'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # API endpoints
    path('api/usage/', views.usage_stats_api, name='usage_api'),
    path('api/check-download/<int:design_id>/', views.check_download_access, name='check_download'),
    path('api/check-ai/', views.check_ai_access, name='check_ai'),
    path('api/formats/', views.allowed_formats_api, name='allowed_formats'),
    path('api/apply-coupon/', views.apply_coupon_api, name='apply_coupon'),
]
