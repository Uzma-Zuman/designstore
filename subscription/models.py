from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid


class Plan(models.Model):
    DURATION_CHOICES = [
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
        ('lifetime', 'Lifetime'),
    ]

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    duration = models.CharField(max_length=20, choices=DURATION_CHOICES, default='monthly')
    duration_days = models.PositiveIntegerField(default=30, help_text='0 for lifetime')
    price_monthly = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    price_yearly = models.DecimalField(max_digits=10, decimal_places=2, default=0, blank=True, null=True)
    setup_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # Download limits (0 = unlimited)
    max_downloads_per_month = models.PositiveIntegerField(default=5, help_text='0 = unlimited')
    max_downloads_per_day = models.PositiveIntegerField(default=0, help_text='0 = no daily limit')

    # AI limits (0 = unlimited)
    max_ai_generations_per_month = models.PositiveIntegerField(default=5, help_text='0 = unlimited')
    max_ai_generations_per_day = models.PositiveIntegerField(default=5, help_text='0 = unlimited')
    max_ai_regenerations_per_design = models.PositiveIntegerField(default=1, help_text='0 = unlimited')
    max_ai_chat_history = models.PositiveIntegerField(default=5, help_text='0 = unlimited')
    max_ai_versions = models.PositiveIntegerField(default=3, help_text='0 = unlimited')

    # Download format access
    allow_figma = models.BooleanField(default=False)
    allow_svg = models.BooleanField(default=False)
    allow_pdf = models.BooleanField(default=False)
    allow_png = models.BooleanField(default=True)
    allow_jpg = models.BooleanField(default=False)
    allow_zip = models.BooleanField(default=False)
    allow_ai = models.BooleanField(default=False)
    allow_psd = models.BooleanField(default=False)
    allow_sketch = models.BooleanField(default=False)
    allow_xd = models.BooleanField(default=False)

    # Feature flags
    has_commercial_license = models.BooleanField(default=False)
    has_team_license = models.BooleanField(default=False)
    has_high_resolution = models.BooleanField(default=False)
    has_priority_support = models.BooleanField(default=False)
    has_priority_ai_queue = models.BooleanField(default=False)
    has_ai_design_system = models.BooleanField(default=False)
    has_html_export = models.BooleanField(default=False)
    has_design_tokens_export = models.BooleanField(default=False)
    has_component_library = models.BooleanField(default=False)
    has_unlimited_downloads = models.BooleanField(default=False)
    has_unlimited_ai = models.BooleanField(default=False)

    # Premium design access
    can_download_premium_designs = models.BooleanField(default=False, help_text='Free plans cannot download premium designs')

    # Display
    badge_text = models.CharField(max_length=50, blank=True, help_text='e.g. "Most Popular"')
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    is_public = models.BooleanField(default=True)
    features_list = models.JSONField(default=list, blank=True, help_text='Extra feature bullets for display')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['sort_order', 'price_monthly']
        verbose_name = 'Plan'
        verbose_name_plural = 'Plans'

    def __str__(self):
        return self.name

    @property
    def price(self):
        return self.price_monthly


class UserPlan(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
        ('pending', 'Pending'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='subscription_plan')
    plan = models.ForeignKey(Plan, on_delete=models.SET_NULL, null=True, related_name='user_plans')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(blank=True, null=True)
    auto_renew = models.BooleanField(default=False)
    cancelled_at = models.DateTimeField(blank=True, null=True)

    # Billing period tracking
    billing_period_start = models.DateTimeField(default=timezone.now)
    billing_period_end = models.DateTimeField(blank=True, null=True)

    # Usage counters for current period
    downloads_used = models.PositiveIntegerField(default=0)
    ai_generations_used_today = models.PositiveIntegerField(default=0)
    ai_generations_used_month = models.PositiveIntegerField(default=0)
    ai_regenerations_used = models.PositiveIntegerField(default=0)
    last_download_date = models.DateField(blank=True, null=True)
    last_ai_date = models.DateField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'User Plan'
        verbose_name_plural = 'User Plans'

    def __str__(self):
        return f'{self.user.username} - {self.plan.name if self.plan else "No Plan"} ({self.status})'

    @property
    def plan_name(self):
        return self.plan.name if self.plan else 'Free'

    @property
    def is_premium(self):
        return self.status == 'active' and self.plan is not None and self.plan.can_download_premium_designs

    @property
    def is_expired(self):
        if self.status != 'active':
            return True
        if self.end_date and timezone.now() >= self.end_date:
            return True
        return False

    @property
    def remaining_downloads(self):
        if not self.plan:
            return 0
        if self.plan.has_unlimited_downloads or self.plan.max_downloads_per_month == 0:
            return 999999
        used = self.downloads_used
        return max(0, self.plan.max_downloads_per_month - used)

    @property
    def remaining_ai_generations_today(self):
        if not self.plan:
            return 0
        if self.plan.has_unlimited_ai or self.plan.max_ai_generations_per_day == 0:
            return 999999
        if self.last_ai_date != timezone.now().date():
            return self.plan.max_ai_generations_per_day
        used = self.ai_generations_used_today
        return max(0, self.plan.max_ai_generations_per_day - used)

    @property
    def remaining_ai_generations_month(self):
        if not self.plan:
            return 0
        if self.plan.has_unlimited_ai or self.plan.max_ai_generations_per_month == 0:
            return 999999
        used = self.ai_generations_used_month
        return max(0, self.plan.max_ai_generations_per_month - used)

    @property
    def remaining_days(self):
        if not self.end_date:
            return 0
        delta = self.end_date - timezone.now()
        return max(0, delta.days)

    def reset_daily_ai_counter(self):
        self.ai_generations_used_today = 0
        self.save(update_fields=['ai_generations_used_today'])

    def reset_monthly_counters(self):
        self.downloads_used = 0
        self.ai_generations_used_month = 0
        self.ai_regenerations_used = 0
        self.save(update_fields=['downloads_used', 'ai_generations_used_month', 'ai_regenerations_used'])


class UsageRecord(models.Model):
    USAGE_TYPES = [
        ('download', 'Download'),
        ('ai_generation', 'AI Generation'),
        ('ai_regeneration', 'AI Regeneration'),
        ('ai_export', 'AI Export'),
        ('figma_export', 'Figma Export'),
        ('svg_export', 'SVG Export'),
        ('pdf_export', 'PDF Export'),
        ('html_export', 'HTML Export'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='usage_records')
    usage_type = models.CharField(max_length=30, choices=USAGE_TYPES)
    plan = models.ForeignKey(Plan, on_delete=models.SET_NULL, null=True, blank=True)

    # Polymorphic target
    design = models.ForeignKey('designs.Design', on_delete=models.SET_NULL, null=True, blank=True)
    ai_design = models.ForeignKey('ai_generator.AIDesign', on_delete=models.SET_NULL, null=True, blank=True)

    file_format = models.CharField(max_length=20, blank=True)
    prompt = models.TextField(blank=True)
    duration = models.FloatField(default=0, help_text='Seconds')
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    # Request metadata
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    device = models.CharField(max_length=20, blank=True)
    browser = models.CharField(max_length=100, blank=True)
    os = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    user_agent = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Usage Record'
        verbose_name_plural = 'Usage Records'
        indexes = [
            models.Index(fields=['user', 'usage_type', 'created_at']),
            models.Index(fields=['usage_type', 'created_at']),
        ]

    def __str__(self):
        return f'{self.user.username} - {self.get_usage_type_display()} ({self.created_at.date()})'


class DownloadToken(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sub_download_tokens')
    design = models.ForeignKey('designs.Design', on_delete=models.CASCADE, related_name='sub_download_tokens')
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Token {self.token} for {self.user.username} - {self.design.title}'

    @property
    def is_expired(self):
        return timezone.now() >= self.expires_at

    @property
    def is_valid(self):
        return not self.is_used and not self.is_expired


class Coupon(models.Model):
    DISCOUNT_TYPE_CHOICES = [
        ('percent', 'Percentage'),
        ('fixed', 'Fixed Amount'),
    ]

    code = models.CharField(max_length=50, unique=True)
    discount_type = models.CharField(max_length=20, choices=DISCOUNT_TYPE_CHOICES, default='percent')
    discount_value = models.DecimalField(max_digits=10, decimal_places=2, help_text='Percentage or fixed amount')
    max_uses = models.PositiveIntegerField(default=0, help_text='0 = unlimited')
    used_count = models.PositiveIntegerField(default=0)
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    min_plan_price = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text='Minimum plan price to apply')
    max_discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text='0 = no max')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.code

    @property
    def is_valid(self):
        now = timezone.now()
        return (
            self.is_active and
            self.valid_from <= now <= self.valid_to and
            (self.max_uses == 0 or self.used_count < self.max_uses)
        )


class Invoice(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subscription_invoices')
    plan = models.ForeignKey(Plan, on_delete=models.SET_NULL, null=True, blank=True)
    number = models.CharField(max_length=50, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    tax = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    coupon = models.ForeignKey(Coupon, on_delete=models.SET_NULL, null=True, blank=True)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=50, blank=True)
    transaction_id = models.CharField(max_length=200, blank=True)
    billing_period_start = models.DateTimeField()
    billing_period_end = models.DateTimeField()
    paid_at = models.DateTimeField(blank=True, null=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Invoice #{self.number} - {self.user.username} (${self.total})'


class UpgradeEvent(models.Model):
    TRIGGER_CHOICES = [
        ('download_limit', 'Download Limit Reached'),
        ('ai_limit', 'AI Generation Limit Reached'),
        ('premium_design', 'Premium Design Access'),
        ('format_restricted', 'Format Restricted'),
        ('manual', 'Manual Upgrade'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='upgrade_events')
    trigger = models.CharField(max_length=30, choices=TRIGGER_CHOICES)
    plan_from = models.ForeignKey(Plan, on_delete=models.SET_NULL, null=True, blank=True, related_name='upgrades_from')
    plan_to = models.ForeignKey(Plan, on_delete=models.SET_NULL, null=True, blank=True, related_name='upgrades_to')
    design = models.ForeignKey('designs.Design', on_delete=models.SET_NULL, null=True, blank=True)
    ai_design = models.ForeignKey('ai_generator.AIDesign', on_delete=models.SET_NULL, null=True, blank=True)
    converted = models.BooleanField(default=False, help_text='Did user upgrade?')
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.get_trigger_display()}'


class AnalyticsSnapshot(models.Model):
    date = models.DateField(unique=True)

    # Downloads
    total_downloads = models.PositiveIntegerField(default=0)
    free_downloads = models.PositiveIntegerField(default=0)
    premium_downloads = models.PositiveIntegerField(default=0)
    unique_downloaders = models.PositiveIntegerField(default=0)

    # AI
    total_ai_generations = models.PositiveIntegerField(default=0)
    successful_ai_generations = models.PositiveIntegerField(default=0)
    failed_ai_generations = models.PositiveIntegerField(default=0)
    unique_ai_users = models.PositiveIntegerField(default=0)

    # Revenue
    subscription_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    new_subscriptions = models.PositiveIntegerField(default=0)
    cancelled_subscriptions = models.PositiveIntegerField(default=0)
    active_subscriptions_count = models.PositiveIntegerField(default=0)

    # Users
    new_registrations = models.PositiveIntegerField(default=0)
    active_users = models.PositiveIntegerField(default=0)

    # Top stats (JSON for flexibility)
    top_downloaded_designs = models.JSONField(default=list, blank=True)
    top_ai_prompts = models.JSONField(default=list, blank=True)
    top_countries = models.JSONField(default=list, blank=True)
    top_browsers = models.JSONField(default=list, blank=True)
    top_devices = models.JSONField(default=list, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']
        verbose_name = 'Analytics Snapshot'
        verbose_name_plural = 'Analytics Snapshots'

    def __str__(self):
        return f'Analytics {self.date}'


class RateLimit(models.Model):
    INTERVAL_CHOICES = [
        ('second', 'Per Second'),
        ('minute', 'Per Minute'),
        ('hour', 'Per Hour'),
        ('day', 'Per Day'),
    ]

    name = models.CharField(max_length=100, unique=True)
    path_pattern = models.CharField(max_length=200, help_text='URL pattern to limit, e.g. /ai-generator/api/generate/')
    method = models.CharField(max_length=10, default='POST', help_text='HTTP method')
    max_requests = models.PositiveIntegerField(default=10)
    interval = models.CharField(max_length=20, choices=INTERVAL_CHOICES, default='minute')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.max_requests}/{self.interval})'
