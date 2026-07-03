from django.db import models


class SeoMetadata(models.Model):
    content_type = models.CharField(max_length=100, db_index=True)
    object_id = models.PositiveIntegerField(db_index=True)

    seo_title = models.CharField(max_length=200, blank=True)
    seo_description = models.TextField(blank=True)
    seo_keywords = models.CharField(max_length=500, blank=True)

    og_title = models.CharField(max_length=200, blank=True)
    og_description = models.TextField(blank=True)
    og_image = models.ImageField(upload_to='seo/og/', blank=True, null=True)

    twitter_title = models.CharField(max_length=200, blank=True)
    twitter_description = models.TextField(blank=True)
    twitter_image = models.ImageField(upload_to='seo/twitter/', blank=True, null=True)

    canonical_url = models.URLField(blank=True)
    robots_index = models.BooleanField(default=True, help_text='Allow search engines to index this page')
    robots_follow = models.BooleanField(default=True, help_text='Allow search engines to follow links')

    focus_keywords = models.CharField(max_length=500, blank=True, help_text='Primary keywords for this page')
    schema_type = models.CharField(max_length=100, blank=True, help_text='Custom schema.org type')

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'SEO Metadata'
        verbose_name_plural = 'SEO Metadata'
        unique_together = ('content_type', 'object_id')

    def __str__(self):
        return f'{self.content_type}#{self.object_id} — {self.seo_title or "No Title"}'
