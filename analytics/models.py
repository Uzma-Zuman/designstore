from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class VisitorAnalytics(models.Model):
    session_key = models.CharField(max_length=40, db_index=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    country = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    region = models.CharField(max_length=100, blank=True)
    timezone = models.CharField(max_length=100, blank=True)
    device_type = models.CharField(max_length=20, blank=True, help_text='desktop, tablet, mobile')
    browser = models.CharField(max_length=100, blank=True)
    browser_version = models.CharField(max_length=50, blank=True)
    os = models.CharField(max_length=100, blank=True)
    os_version = models.CharField(max_length=50, blank=True)
    referral_source = models.CharField(max_length=200, blank=True, help_text='google, facebook, direct, etc.')
    referral_url = models.URLField(blank=True)
    landing_page = models.CharField(max_length=500, blank=True)
    exit_page = models.CharField(max_length=500, blank=True)
    search_keywords = models.CharField(max_length=500, blank=True)
    session_duration = models.PositiveIntegerField(default=0, help_text='seconds')
    pages_visited = models.PositiveIntegerField(default=0)
    clicks = models.PositiveIntegerField(default=0)
    downloads = models.PositiveIntegerField(default=0)
    is_authenticated = models.BooleanField(default=False)
    is_returning = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Visitor analytics'

    def __str__(self):
        return f'{self.ip_address} - {self.created_at.date()}'


class DesignAnalytics(models.Model):
    design = models.ForeignKey('designs.Design', on_delete=models.CASCADE, related_name='analytics')
    total_views = models.PositiveIntegerField(default=0)
    unique_views = models.PositiveIntegerField(default=0)
    total_downloads = models.PositiveIntegerField(default=0)
    unique_downloads = models.PositiveIntegerField(default=0)
    wishlist_count = models.PositiveIntegerField(default=0)
    avg_rating = models.FloatField(default=0)
    review_count = models.PositiveIntegerField(default=0)
    share_count = models.PositiveIntegerField(default=0)
    revenue_generated = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    conversion_rate = models.FloatField(default=0, help_text='percentage')
    popularity_score = models.FloatField(default=0)
    last_download = models.DateTimeField(null=True, blank=True)
    most_active_country = models.CharField(max_length=100, blank=True)
    traffic_source = models.CharField(max_length=200, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Design analytics'

    def __str__(self):
        return f'Analytics: {self.design.title}'


class SearchAnalytics(models.Model):
    keyword = models.CharField(max_length=200, db_index=True)
    result_count = models.PositiveIntegerField(default=0)
    is_no_result = models.BooleanField(default=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    session_key = models.CharField(max_length=40, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Search analytics'

    def __str__(self):
        return f'{self.keyword} ({self.result_count} results)'


class PageAnalytics(models.Model):
    page_url = models.CharField(max_length=500, db_index=True)
    page_title = models.CharField(max_length=500, blank=True)
    views = models.PositiveIntegerField(default=0)
    unique_views = models.PositiveIntegerField(default=0)
    avg_time_on_page = models.FloatField(default=0, help_text='seconds')
    bounce_count = models.PositiveIntegerField(default=0)
    exit_count = models.PositiveIntegerField(default=0)
    date = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ['-date']
        verbose_name_plural = 'Page analytics'
        unique_together = ('page_url', 'date')

    def __str__(self):
        return f'{self.page_url} - {self.date}'


class ClickAnalytics(models.Model):
    element = models.CharField(max_length=200, help_text='hero_btn, pricing_btn, etc.')
    page = models.CharField(max_length=500, blank=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    session_key = models.CharField(max_length=40, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Click analytics'

    def __str__(self):
        return f'{self.element} on {self.page}'


class RevenueAnalytics(models.Model):
    date = models.DateField(unique=True)
    total_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    subscription_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    download_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    order_count = models.PositiveIntegerField(default=0)
    subscription_count = models.PositiveIntegerField(default=0)
    refund_count = models.PositiveIntegerField(default=0)
    refund_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    class Meta:
        ordering = ['-date']
        verbose_name_plural = 'Revenue analytics'

    def __str__(self):
        return f'Revenue {self.date}: ${self.total_revenue}'
