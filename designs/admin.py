from django.contrib import admin
from .models import Category, SubCategory, Tag, Design, DesignGallery, Review, Download, Wishlist


class DesignGalleryInline(admin.TabularInline):
    model = DesignGallery
    extra = 1
    ordering = ['order']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'description', 'seo_title']
    prepopulated_fields = {'slug': ('name',)}
    fieldsets = [
        ('Basic', {'fields': ['name', 'slug', 'description', 'image', 'icon']}),
        ('SEO', {'fields': ['seo_title', 'seo_description', 'seo_keywords']}),
        ('Status', {'fields': ['is_active', 'is_featured', 'is_trending', 'show_on_homepage', 'display_order']}),
    ]


@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'is_active', 'display_order']
    list_filter = ['is_active', 'category']
    search_fields = ['name', 'seo_title']
    prepopulated_fields = {'slug': ('name',)}
    fieldsets = [
        ('Basic', {'fields': ['name', 'slug', 'category', 'description', 'image']}),
        ('SEO', {'fields': ['seo_title', 'seo_description', 'seo_keywords']}),
        ('Status', {'fields': ['is_active', 'display_order']}),
    ]


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Design)
class DesignAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'type', 'price', 'downloads', 'rating_avg', 'is_featured', 'is_active', 'created_at']
    list_filter = ['type', 'is_featured', 'is_active', 'category']
    search_fields = ['title', 'description', 'seo_title', 'seo_keywords']
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ['tags']
    inlines = [DesignGalleryInline]
    date_hierarchy = 'created_at'
    fieldsets = [
        ('Basic Information', {'fields': ['title', 'slug', 'description', 'short_description', 'category', 'sub_category', 'tags']}),
        ('Pricing & Type', {'fields': ['type', 'price', 'discount', 'license']}),
        ('SEO', {'fields': ['seo_title', 'seo_description', 'seo_keywords', 'og_image', 'canonical_url']}),
        ('Media & Files', {'fields': ['preview_image', 'thumbnail', 'hero_image', 'cover_image', 'download_file']}),
        ('Details', {'fields': ['features', 'whats_included', 'compatibility', 'version', 'file_size']}),
        ('Statistics', {'fields': ['downloads', 'view_count', 'rating_avg', 'rating_count']}),
        ('Status', {'fields': ['is_featured', 'is_active', 'is_trending', 'is_popular', 'show_on_homepage']}),
    ]


@admin.register(DesignGallery)
class DesignGalleryAdmin(admin.ModelAdmin):
    list_display = ['design', 'order', 'alt_text']
    list_filter = ['design']
    ordering = ['design', 'order']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['design', 'user', 'rating', 'is_approved', 'created_at']
    list_filter = ['rating', 'is_approved']
    search_fields = ['text', 'user__username', 'design__title']
    date_hierarchy = 'created_at'
    actions = ['approve_reviews']

    def approve_reviews(self, request, queryset):
        queryset.update(is_approved=True)
    approve_reviews.short_description = 'Approve selected reviews'


@admin.register(Download)
class DownloadAdmin(admin.ModelAdmin):
    list_display = ['user', 'design', 'downloaded_at']
    search_fields = ['user__username', 'design__title']
    date_hierarchy = 'downloaded_at'


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ['user', 'design', 'added_at']
    search_fields = ['user__username', 'design__title']
    date_hierarchy = 'added_at'
