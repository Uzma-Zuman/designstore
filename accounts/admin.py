from django.contrib import admin
from .models import Profile, Notification, UserActivity


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'is_premium', 'premium_expiry', 'created_at']
    list_filter = ['is_premium']
    search_fields = ['user__username', 'user__email']
    raw_id_fields = ['user']
    date_hierarchy = 'created_at'


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'type', 'is_read', 'created_at']
    list_filter = ['type', 'is_read']
    search_fields = ['user__username', 'message']
    date_hierarchy = 'created_at'


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'target_type', 'created_at']
    list_filter = ['action']
    search_fields = ['user__username', 'action']
    date_hierarchy = 'created_at'
