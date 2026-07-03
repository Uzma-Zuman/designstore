from django.contrib import admin
from .models import BlogCategory, Blog, Comment


@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'author', 'is_published', 'published_at', 'created_at']
    list_filter = ['is_published', 'category']
    search_fields = ['title', 'content', 'excerpt', 'seo_title', 'seo_keywords']
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'published_at'
    fieldsets = [
        ('Content', {'fields': ['title', 'slug', 'category', 'author', 'content', 'excerpt']}),
        ('Media', {'fields': ['featured_image']}),
        ('SEO', {'fields': ['seo_title', 'seo_description', 'seo_keywords', 'og_image', 'canonical_url']}),
        ('Metadata', {'fields': ['tags']}),
        ('Publishing', {'fields': ['is_published', 'published_at']}),
    ]


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['blog', 'user', 'is_approved', 'created_at']
    list_filter = ['is_approved']
    search_fields = ['text', 'user__username', 'blog__title']
    date_hierarchy = 'created_at'
    actions = ['approve_comments']

    def approve_comments(self, request, queryset):
        queryset.update(is_approved=True)
    approve_comments.short_description = 'Approve selected comments'
