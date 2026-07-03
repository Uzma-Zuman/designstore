from django.contrib import admin
from django.db.models import Count, Sum, Q
from django.utils import timezone
from django.template.response import TemplateResponse
from django.urls import path
from .models import (
    Plan, UserPlan, UsageRecord, DownloadToken,
    Coupon, Invoice, UpgradeEvent, AnalyticsSnapshot, RateLimit
)


class PlanAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'slug', 'price_monthly', 'duration', 'max_downloads_per_month',
        'max_ai_generations_per_day', 'is_active', 'sort_order',
        'active_users_count'
    ]
    list_editable = ['is_active', 'sort_order', 'max_downloads_per_month', 'max_ai_generations_per_day']
    list_filter = ['is_active', 'duration', 'has_commercial_license', 'has_unlimited_downloads']
    search_fields = ['name', 'slug', 'description']
    prepopulated_fields = {'slug': ('name',)}
    fieldsets = [
        ('Basic Info', {'fields': ['name', 'slug', 'description', 'duration', 'duration_days',
                                    'price_monthly', 'price_yearly', 'setup_fee', 'badge_text',
                                    'sort_order', 'is_active', 'is_public', 'features_list']}),
        ('Download Limits', {'fields': ['max_downloads_per_month', 'max_downloads_per_day',
                                         'can_download_premium_designs', 'has_unlimited_downloads']}),
        ('AI Generator Limits', {'fields': ['max_ai_generations_per_month', 'max_ai_generations_per_day',
                                             'max_ai_regenerations_per_design', 'max_ai_chat_history',
                                             'max_ai_versions', 'has_unlimited_ai']}),
        ('File Format Access', {'fields': ['allow_figma', 'allow_svg', 'allow_pdf', 'allow_png',
                                            'allow_jpg', 'allow_zip', 'allow_ai', 'allow_psd',
                                            'allow_sketch', 'allow_xd']}),
        ('Features', {'fields': ['has_commercial_license', 'has_team_license', 'has_high_resolution',
                                  'has_priority_support', 'has_priority_ai_queue',
                                  'has_ai_design_system', 'has_html_export',
                                  'has_design_tokens_export', 'has_component_library']}),
    ]
    actions = ['enable_plans', 'disable_plans', 'set_unlimited_downloads', 'set_limited_downloads']

    def active_users_count(self, obj):
        return UserPlan.objects.filter(plan=obj, status='active').count()
    active_users_count.short_description = 'Active Users'

    def enable_plans(self, request, queryset):
        queryset.update(is_active=True)
    enable_plans.short_description = 'Enable selected plans'

    def disable_plans(self, request, queryset):
        queryset.update(is_active=False)
    disable_plans.short_description = 'Disable selected plans'

    def set_unlimited_downloads(self, request, queryset):
        queryset.update(has_unlimited_downloads=True, max_downloads_per_month=0)
    set_unlimited_downloads.short_description = 'Set unlimited downloads'

    def set_limited_downloads(self, request, queryset):
        queryset.update(has_unlimited_downloads=False, max_downloads_per_month=5)
    set_limited_downloads.short_description = 'Set limited downloads (5/mo)'


class UserPlanAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'plan_name', 'status', 'downloads_used', 'downloads_remaining',
        'ai_used_today', 'ai_remaining', 'end_date', 'auto_renew'
    ]
    list_filter = ['status', 'plan', 'auto_renew', 'created_at']
    search_fields = ['user__username', 'user__email']
    date_hierarchy = 'created_at'
    actions = ['activate_plans', 'expire_plans', 'cancel_plans', 'reset_monthly_counters']

    def plan_name(self, obj):
        return obj.plan.name if obj.plan else 'Free'
    plan_name.short_description = 'Plan'

    def downloads_remaining(self, obj):
        return obj.remaining_downloads
    downloads_remaining.short_description = 'Downloads Left'

    def ai_used_today(self, obj):
        return obj.ai_generations_used_today
    ai_used_today.short_description = 'AI Today'

    def ai_remaining(self, obj):
        return obj.remaining_ai_generations_today
    ai_remaining.short_description = 'AI Left'

    def activate_plans(self, request, queryset):
        queryset.update(status='active')
    activate_plans.short_description = 'Set status to Active'

    def expire_plans(self, request, queryset):
        queryset.update(status='expired')
    expire_plans.short_description = 'Set status to Expired'

    def cancel_plans(self, request, queryset):
        queryset.update(status='cancelled', cancelled_at=timezone.now())
    cancel_plans.short_description = 'Cancel selected plans'

    def reset_monthly_counters(self, request, queryset):
        for up in queryset:
            up.reset_monthly_counters()
    reset_monthly_counters.short_description = 'Reset monthly usage counters'


class UsageRecordAdmin(admin.ModelAdmin):
    list_display = ['user', 'usage_type', 'plan_name', 'file_format', 'success', 'duration', 'created_at']
    list_filter = ['usage_type', 'success', 'created_at', 'plan']
    search_fields = ['user__username', 'prompt', 'file_format']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']

    def plan_name(self, obj):
        return obj.plan.name if obj.plan else 'Free'
    plan_name.short_description = 'Plan'

    def has_view_permission(self, request, obj=None):
        return request.user.is_staff


class DownloadTokenAdmin(admin.ModelAdmin):
    list_display = ['user', 'design', 'token', 'is_used', 'is_expired', 'expires_at', 'created_at']
    list_filter = ['is_used', 'created_at']
    search_fields = ['user__username', 'token']
    readonly_fields = ['token', 'created_at']

    def is_expired(self, obj):
        return obj.is_expired
    is_expired.boolean = True


class CouponAdmin(admin.ModelAdmin):
    list_display = ['code', 'discount_type', 'discount_value', 'used_count', 'max_uses',
                     'valid_from', 'valid_to', 'is_active']
    list_editable = ['is_active']
    list_filter = ['discount_type', 'is_active']
    search_fields = ['code']
    actions = ['activate_coupons', 'deactivate_coupons']

    def activate_coupons(self, request, queryset):
        queryset.update(is_active=True)
    activate_coupons.short_description = 'Activate selected coupons'

    def deactivate_coupons(self, request, queryset):
        queryset.update(is_active=False)
    deactivate_coupons.short_description = 'Deactivate selected coupons'


class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['number', 'user', 'plan_name', 'total', 'status', 'paid_at', 'created_at']
    list_filter = ['status', 'payment_method', 'created_at']
    search_fields = ['number', 'user__username', 'transaction_id']
    date_hierarchy = 'created_at'
    readonly_fields = ['number', 'created_at']

    def plan_name(self, obj):
        return obj.plan.name if obj.plan else ''
    plan_name.short_description = 'Plan'


class UpgradeEventAdmin(admin.ModelAdmin):
    list_display = ['user', 'trigger', 'plan_from', 'plan_to', 'converted', 'created_at']
    list_filter = ['trigger', 'converted', 'created_at']
    search_fields = ['user__username']
    date_hierarchy = 'created_at'


class AnalyticsSnapshotAdmin(admin.ModelAdmin):
    list_display = ['date', 'total_downloads', 'total_ai_generations', 'subscription_revenue',
                     'new_subscriptions', 'new_registrations']
    list_filter = ['date']
    date_hierarchy = 'date'
    readonly_fields = ['date', 'created_at']


class RateLimitAdmin(admin.ModelAdmin):
    list_display = ['name', 'path_pattern', 'method', 'max_requests', 'interval', 'is_active']
    list_editable = ['max_requests', 'interval', 'is_active']
    list_filter = ['is_active', 'interval', 'method']
    search_fields = ['name', 'path_pattern']


admin.site.register(Plan, PlanAdmin)
admin.site.register(UserPlan, UserPlanAdmin)
admin.site.register(UsageRecord, UsageRecordAdmin)
admin.site.register(DownloadToken, DownloadTokenAdmin)
admin.site.register(Coupon, CouponAdmin)
admin.site.register(Invoice, InvoiceAdmin)
admin.site.register(UpgradeEvent, UpgradeEventAdmin)
admin.site.register(AnalyticsSnapshot, AnalyticsSnapshotAdmin)
admin.site.register(RateLimit, RateLimitAdmin)
