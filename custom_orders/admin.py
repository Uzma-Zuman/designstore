from django.contrib import admin
from .models import CustomOrder


@admin.register(CustomOrder)
class CustomOrderAdmin(admin.ModelAdmin):
    list_display = ['user', 'project_type', 'budget', 'status', 'created_at']
    list_filter = ['status', 'project_type']
    search_fields = ['user__username', 'description', 'contact_email']
    date_hierarchy = 'created_at'
    fieldsets = [
        ('Client Information', {'fields': ['user', 'contact_email', 'contact_phone']}),
        ('Project Details', {'fields': ['project_type', 'budget', 'deadline', 'description', 'reference_file']}),
        ('Admin', {'fields': ['status', 'admin_notes', 'response']}),
    ]
