from django.contrib import admin
from .models import SeoMetadata


@admin.register(SeoMetadata)
class SeoMetadataAdmin(admin.ModelAdmin):
    list_display = [
        'content_type', 'object_id', 'seo_title', 'robots_index',
        'robots_follow', 'is_active', 'updated_at'
    ]
    list_filter = ['content_type', 'robots_index', 'robots_follow', 'is_active']
    search_fields = ['seo_title', 'seo_description', 'focus_keywords', 'content_type']
    list_editable = ['robots_index', 'robots_follow', 'is_active']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = [
        ('Target', {'fields': ['content_type', 'object_id', 'is_active']}),
        ('Meta Tags', {'fields': ['seo_title', 'seo_description', 'seo_keywords', 'focus_keywords']}),
        ('Open Graph', {'fields': ['og_title', 'og_description', 'og_image']}),
        ('Twitter Cards', {'fields': ['twitter_title', 'twitter_description', 'twitter_image']}),
        ('Technical', {'fields': ['canonical_url', 'robots_index', 'robots_follow', 'schema_type']}),
        ('Timestamps', {'fields': ['created_at', 'updated_at']}),
    ]
