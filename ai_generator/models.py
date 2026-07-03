from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid


class AIPromptCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    icon = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['sort_order', 'name']
        verbose_name = 'Prompt Category'
        verbose_name_plural = 'Prompt Categories'

    def __str__(self):
        return self.name


class AIPrompt(models.Model):
    DIFFICULTY_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    text = models.TextField()
    category = models.ForeignKey(
        AIPromptCategory, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='prompts'
    )
    icon = models.CharField(max_length=50, blank=True)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='intermediate')
    is_featured = models.BooleanField(default=False)
    is_popular = models.BooleanField(default=False)
    usage_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_featured', '-usage_count']
        verbose_name = 'AI Prompt'
        verbose_name_plural = 'Prompt Library'

    def __str__(self):
        return self.text[:60]


class AICollection(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_collections')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='ri-folder-line')
    color = models.CharField(max_length=20, default='#FBBF24')
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['sort_order', 'name']
        verbose_name = 'AI Collection'
        verbose_name_plural = 'AI Collections'

    def __str__(self):
        return f'{self.user.username} - {self.name}'


class AIFolder(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_folders')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    name = models.CharField(max_length=200)
    icon = models.CharField(max_length=50, default='ri-folder-2-line')
    color = models.CharField(max_length=20, default='#FBBF24')
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['sort_order', 'name']
        verbose_name = 'AI Folder'
        verbose_name_plural = 'AI Folders'

    def __str__(self):
        return f'{self.user.username} - {self.name}'


class AIDesign(models.Model):
    STATUS_CHOICES = [
        ('generating', 'Generating'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    DESIGN_TYPE_CHOICES = [
        ('dashboard', 'Dashboard'),
        ('landing', 'Landing Page'),
        ('mobile_app', 'Mobile App'),
        ('web_app', 'Web Application'),
        ('ecommerce', 'E-commerce'),
        ('saas', 'SaaS'),
        ('portfolio', 'Portfolio'),
        ('blog', 'Blog'),
        ('admin', 'Admin Panel'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_designs')
    prompt = models.TextField()
    design_type = models.CharField(max_length=20, choices=DESIGN_TYPE_CHOICES, default='other')
    preview = models.ImageField(upload_to='ai_generated/', blank=True, null=True)
    thumbnail = models.ImageField(upload_to='ai_generated/thumbs/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='completed')
    collection = models.ForeignKey(
        AICollection, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='designs'
    )
    folder = models.ForeignKey(
        AIFolder, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='designs'
    )
    downloads = models.PositiveIntegerField(default=0)
    edits_count = models.PositiveIntegerField(default=0)
    version = models.PositiveIntegerField(default=1)
    generation_time = models.FloatField(default=0)
    is_saved = models.BooleanField(default=False)
    is_favorite = models.BooleanField(default=False)
    tags = models.CharField(max_length=500, blank=True, help_text='Comma-separated tags')
    seo_title = models.CharField(max_length=200, blank=True, help_text='Custom <title> tag')
    seo_description = models.TextField(blank=True, help_text='Meta description')
    seo_keywords = models.CharField(max_length=500, blank=True, help_text='Comma-separated focus keywords')
    og_image = models.ImageField(upload_to='ai_generated/og/', blank=True, null=True, help_text='Open Graph image')
    canonical_url = models.URLField(blank=True, help_text='Custom canonical URL')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'AI Design'
        verbose_name_plural = 'AI Designs'

    def __str__(self):
        return f'{self.user.username} - {self.prompt[:50]}'


class AIDesignVersion(models.Model):
    design = models.ForeignKey(AIDesign, on_delete=models.CASCADE, related_name='versions')
    prompt = models.TextField()
    generated_html = models.TextField(blank=True)
    generated_css = models.TextField(blank=True)
    preview = models.ImageField(upload_to='ai_generated/versions/', blank=True, null=True)
    version_number = models.PositiveIntegerField()
    changes_summary = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-version_number']
        verbose_name = 'AI Design Version'
        verbose_name_plural = 'AI Design Versions'

    def __str__(self):
        return f'{self.design.id} v{self.version_number}'


class AIDesignTemplate(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    design_type = models.CharField(max_length=20, choices=AIDesign.DESIGN_TYPE_CHOICES, default='other')
    thumbnail = models.ImageField(upload_to='ai_templates/', blank=True, null=True)
    preview_html = models.TextField(blank=True)
    preview_css = models.TextField(blank=True)
    prompt_template = models.TextField(help_text='Template prompt with {variable} placeholders')
    is_premium = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    usage_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-usage_count', 'name']
        verbose_name = 'Design Template'
        verbose_name_plural = 'Design Templates'

    def __str__(self):
        return self.name


class AIGenerationLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='generation_logs')
    prompt = models.TextField()
    design_type = models.CharField(max_length=20, blank=True)
    model_used = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20)
    duration = models.FloatField(default=0)
    error_message = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Generation Log'
        verbose_name_plural = 'Generation Logs'

    def __str__(self):
        return f'{self.user.username if self.user else "Anonymous"} - {self.prompt[:40]}'


class AIDesignAnalytics(models.Model):
    design = models.ForeignKey(AIDesign, on_delete=models.CASCADE, related_name='analytics')
    views = models.PositiveIntegerField(default=0)
    unique_views = models.PositiveIntegerField(default=0)
    downloads_png = models.PositiveIntegerField(default=0)
    downloads_jpg = models.PositiveIntegerField(default=0)
    downloads_pdf = models.PositiveIntegerField(default=0)
    downloads_svg = models.PositiveIntegerField(default=0)
    shares = models.PositiveIntegerField(default=0)
    last_viewed = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Design Analytics'
        verbose_name_plural = 'Design Analytics'

    def __str__(self):
        return f'Analytics for Design #{self.design.id}'


class AIDesignShare(models.Model):
    design = models.ForeignKey(AIDesign, on_delete=models.CASCADE, related_name='shares')
    share_uuid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    is_public = models.BooleanField(default=False)
    allow_download = models.BooleanField(default=True)
    allow_fork = models.BooleanField(default=False)
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Design Share'
        verbose_name_plural = 'Design Shares'

    def __str__(self):
        return f'Share {self.share_uuid} - Design #{self.design.id}'

    def is_expired(self):
        return self.expires_at and timezone.now() > self.expires_at
