from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='categories/', blank=True, null=True)
    icon = models.CharField(max_length=50, blank=True, help_text='Remix icon class')
    banner = models.ImageField(upload_to='categories/banners/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    is_trending = models.BooleanField(default=False)
    show_on_homepage = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    seo_title = models.CharField(max_length=200, blank=True)
    seo_description = models.TextField(blank=True)
    seo_keywords = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['display_order', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('designs:category_detail', args=[self.slug])

    def __str__(self):
        return self.name


class SubCategory(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='subcategories')
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='subcategories/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    seo_title = models.CharField(max_length=200, blank=True, help_text='Custom <title> tag')
    seo_description = models.TextField(blank=True, help_text='Meta description')
    seo_keywords = models.CharField(max_length=500, blank=True, help_text='Comma-separated focus keywords')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Sub categories'
        ordering = ['display_order', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.category.name} - {self.name}'


class Tag(models.Model):
    name = models.CharField(max_length=50)
    slug = models.SlugField(unique=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Design(models.Model):
    TYPE_CHOICES = (
        ('free', 'Free'),
        ('premium', 'Premium'),
    )
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    )
    LICENSE_CHOICES = (
        ('regular', 'Regular License'),
        ('extended', 'Extended License'),
    )

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    short_description = models.CharField(max_length=300, blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='designs')
    sub_category = models.ForeignKey(SubCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='designs')
    tags = models.ManyToManyField(Tag, related_name='designs', blank=True)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='free')
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text='Discount percentage')
    license = models.CharField(max_length=20, choices=LICENSE_CHOICES, default='regular')
    version = models.CharField(max_length=20, blank=True, default='1.0')
    compatibility = models.CharField(max_length=200, blank=True, help_text='e.g., Figma, Sketch, Adobe XD')
    file_size = models.CharField(max_length=50, blank=True)
    designer_name = models.CharField(max_length=200, blank=True)

    preview_image = models.ImageField(upload_to='designs/previews/', blank=True, null=True)
    thumbnail = models.ImageField(upload_to='designs/thumbnails/', blank=True, null=True)
    hero_image = models.ImageField(upload_to='designs/hero/', blank=True, null=True)
    cover_image = models.ImageField(upload_to='designs/covers/', blank=True, null=True)
    download_image = models.ImageField(upload_to='designs/downloads/', blank=True, null=True)
    figma_thumbnail = models.ImageField(upload_to='designs/figma/', blank=True, null=True)
    video_preview = models.FileField(upload_to='designs/videos/', blank=True, null=True)

    youtube_url = models.URLField(blank=True)
    behance_url = models.URLField(blank=True)
    dribbble_url = models.URLField(blank=True)
    live_preview_url = models.URLField(blank=True)

    download_file = models.FileField(upload_to='designs/files/', blank=True, null=True)
    zip_file = models.FileField(upload_to='designs/files/zip/', blank=True, null=True)
    rar_file = models.FileField(upload_to='designs/files/rar/', blank=True, null=True)
    fig_file = models.FileField(upload_to='designs/files/fig/', blank=True, null=True)
    xd_file = models.FileField(upload_to='designs/files/xd/', blank=True, null=True)
    sketch_file = models.FileField(upload_to='designs/files/sketch/', blank=True, null=True)
    psd_file = models.FileField(upload_to='designs/files/psd/', blank=True, null=True)
    ai_file = models.FileField(upload_to='designs/files/ai/', blank=True, null=True)
    svg_file = models.FileField(upload_to='designs/files/svg/', blank=True, null=True)
    pdf_file = models.FileField(upload_to='designs/files/pdf/', blank=True, null=True)
    png_file = models.FileField(upload_to='designs/files/png/', blank=True, null=True)
    jpg_file = models.FileField(upload_to='designs/files/jpg/', blank=True, null=True)
    jpeg_file = models.FileField(upload_to='designs/files/jpeg/', blank=True, null=True)
    webp_file = models.FileField(upload_to='designs/files/webp/', blank=True, null=True)
    json_file = models.FileField(upload_to='designs/files/json/', blank=True, null=True)
    documentation_file = models.FileField(upload_to='designs/files/docs/', blank=True, null=True)
    fonts_file = models.FileField(upload_to='designs/files/fonts/', blank=True, null=True)
    assets_file = models.FileField(upload_to='designs/files/assets/', blank=True, null=True)

    external_download_link = models.URLField(blank=True, null=True)
    figma_link = models.URLField(blank=True, null=True)
    google_drive_link = models.URLField(blank=True, null=True)
    dropbox_link = models.URLField(blank=True, null=True)
    mega_link = models.URLField(blank=True, null=True)

    version_history = models.TextField(blank=True, help_text='Version history as JSON')
    change_logs = models.TextField(blank=True)
    system_requirements = models.TextField(blank=True)
    features = models.JSONField(blank=True, default=list)
    whats_included = models.JSONField(blank=True, default=list)
    installation_guide = models.TextField(blank=True)

    release_date = models.DateTimeField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')

    seo_title = models.CharField(max_length=200, blank=True)
    seo_description = models.TextField(blank=True)
    seo_keywords = models.CharField(max_length=500, blank=True)
    og_image = models.ImageField(upload_to='designs/og/', blank=True, null=True)
    canonical_url = models.URLField(blank=True)

    downloads = models.PositiveIntegerField(default=0)
    view_count = models.PositiveIntegerField(default=0)
    wishlist_count = models.PositiveIntegerField(default=0)
    rating_avg = models.FloatField(default=0)
    rating_count = models.PositiveIntegerField(default=0)

    is_featured = models.BooleanField(default=False)
    is_trending = models.BooleanField(default=False)
    is_new = models.BooleanField(default=False)
    is_on_sale = models.BooleanField(default=False)
    is_premium = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_popular = models.BooleanField(default=False)
    show_on_homepage = models.BooleanField(default=True)

    featured_badge = models.BooleanField(default=False, help_text='Show "Featured" badge')
    trending_badge = models.BooleanField(default=False, help_text='Show "Trending" badge')
    new_badge = models.BooleanField(default=False, help_text='Show "New" badge')
    sale_badge = models.BooleanField(default=False, help_text='Show "Sale" badge')
    premium_badge = models.BooleanField(default=False, help_text='Show "Premium" badge')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Design.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('designs:design_detail', args=[self.id])

    def __str__(self):
        return self.title


class DesignGallery(models.Model):
    design = models.ForeignKey(Design, on_delete=models.CASCADE, related_name='gallery')
    image = models.ImageField(upload_to='designs/gallery/')
    alt_text = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name_plural = 'Design galleries'

    def __str__(self):
        return f'{self.design.title} - Image {self.order}'


class Review(models.Model):
    design = models.ForeignKey(Design, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')])
    text = models.TextField()
    is_approved = models.BooleanField(default=False)
    is_pinned = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    admin_reply = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('design', 'user')

    def __str__(self):
        return f'{self.user.username} - {self.design.title} ({self.rating})'


class Download(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='downloads')
    design = models.ForeignKey(Design, on_delete=models.CASCADE, related_name='download_records')
    downloaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-downloaded_at']

    def __str__(self):
        return f'{self.user.username} downloaded {self.design.title}'


class Wishlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist')
    design = models.ForeignKey(Design, on_delete=models.CASCADE, related_name='wishlist_records')
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'design')
        ordering = ['-added_at']

    def __str__(self):
        return f'{self.user.username} - {self.design.title}'
