from django.contrib import admin
from .models import Order, OrderItem, Coupon, Payment, Invoice


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['design', 'price']


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    readonly_fields = ['amount', 'method', 'transaction_id', 'status', 'created_at']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'total', 'status', 'payment_method', 'created_at']
    list_filter = ['status', 'payment_method']
    search_fields = ['user__username', 'billing_name', 'billing_email']
    date_hierarchy = 'created_at'
    inlines = [OrderItemInline, PaymentInline]
    readonly_fields = ['subtotal', 'discount', 'total', 'created_at']
    fieldsets = [
        ('Customer', {'fields': ['user', 'billing_name', 'billing_email']}),
        ('Order Details', {'fields': ['subtotal', 'discount', 'total', 'status', 'notes']}),
        ('Payment', {'fields': ['payment_method', 'coupon']}),
    ]


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ['code', 'discount_percent', 'discount_amount', 'valid_from', 'valid_to', 'max_uses', 'used_count', 'is_active']
    list_filter = ['is_active']
    search_fields = ['code']
    date_hierarchy = 'valid_from'


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['order', 'amount', 'method', 'transaction_id', 'status', 'created_at']
    list_filter = ['status', 'method']
    search_fields = ['transaction_id']
    date_hierarchy = 'created_at'


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['number', 'order', 'created_at']
    search_fields = ['number']
    date_hierarchy = 'created_at'
