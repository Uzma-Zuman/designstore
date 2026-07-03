from django.contrib import admin
from .models import (
    AIPrompt, AIPromptCategory, AIDesign, AIDesignVersion,
    AIDesignTemplate, AIDesignAnalytics, AIDesignShare,
    AICollection, AIFolder, AIGenerationLog
)


class PromptCategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('name',)}
    list_display = ['name', 'slug', 'icon', 'sort_order', 'prompt_count']
    list_editable = ['sort_order']
    search_fields = ['name']

    def prompt_count(self, obj):
        return obj.prompts.count()
    prompt_count.short_description = 'Prompts'


@admin.register(AIPrompt)
class AIPromptAdmin(admin.ModelAdmin):
    list_display = ['text', 'category', 'difficulty', 'is_featured', 'is_popular', 'usage_count', 'created_at']
    list_filter = ['is_featured', 'is_popular', 'category', 'difficulty']
    search_fields = ['text', 'category__name']
    actions = ['mark_featured', 'mark_popular', 'mark_beginner', 'mark_advanced']
    list_select_related = ['category']

    def mark_featured(self, request, queryset):
        queryset.update(is_featured=True)
    mark_featured.short_description = 'Mark as featured'

    def mark_popular(self, request, queryset):
        queryset.update(is_popular=True)
    mark_popular.short_description = 'Mark as popular'

    def mark_beginner(self, request, queryset):
        queryset.update(difficulty='beginner')
    mark_beginner.short_description = 'Set difficulty to Beginner'

    def mark_advanced(self, request, queryset):
        queryset.update(difficulty='advanced')
    mark_advanced.short_description = 'Set difficulty to Advanced'


@admin.register(AIDesign)
class AIDesignAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'prompt_short', 'design_type', 'status', 'downloads', 'is_favorite', 'created_at']
    list_filter = ['status', 'is_saved', 'is_favorite', 'design_type']
    search_fields = ['prompt', 'user__username', 'tags']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    actions = ['reset_download_count']

    def prompt_short(self, obj):
        return obj.prompt[:50]
    prompt_short.short_description = 'Prompt'

    def reset_download_count(self, request, queryset):
        queryset.update(downloads=0)
    reset_download_count.short_description = 'Reset download counts'


@admin.register(AIDesignVersion)
class AIDesignVersionAdmin(admin.ModelAdmin):
    list_display = ['design', 'version_number', 'changes_summary', 'created_at']
    list_filter = ['created_at']


@admin.register(AIDesignTemplate)
class AIDesignTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'design_type', 'is_premium', 'is_active', 'usage_count', 'created_at']
    list_filter = ['design_type', 'is_premium', 'is_active']
    search_fields = ['name', 'description']
    actions = ['mark_premium', 'mark_free']

    def mark_premium(self, request, queryset):
        queryset.update(is_premium=True)
    mark_premium.short_description = 'Mark as premium'

    def mark_free(self, request, queryset):
        queryset.update(is_premium=False)
    mark_free.short_description = 'Mark as free'


@admin.register(AIGenerationLog)
class AIGenerationLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'prompt_short', 'design_type', 'model_used', 'status', 'duration', 'created_at']
    list_filter = ['status', 'design_type', 'created_at']
    search_fields = ['prompt', 'user__username']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']

    def prompt_short(self, obj):
        return obj.prompt[:40]
    prompt_short.short_description = 'Prompt'


@admin.register(AIDesignAnalytics)
class AIDesignAnalyticsAdmin(admin.ModelAdmin):
    list_display = ['design', 'views', 'shares', 'downloads_total', 'last_viewed']
    readonly_fields = ['created_at', 'updated_at']

    def downloads_total(self, obj):
        return obj.downloads_png + obj.downloads_jpg + obj.downloads_pdf + obj.downloads_svg
    downloads_total.short_description = 'Total Downloads'


@admin.register(AIDesignShare)
class AIDesignShareAdmin(admin.ModelAdmin):
    list_display = ['design', 'share_uuid', 'is_public', 'views', 'created_at', 'expires_at']
    list_filter = ['is_public']


@admin.register(AICollection)
class AICollectionAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'design_count', 'sort_order', 'created_at']
    list_editable = ['sort_order']
    search_fields = ['name', 'user__username']

    def design_count(self, obj):
        return obj.designs.count()
    design_count.short_description = 'Designs'


@admin.register(AIFolder)
class AIFolderAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'parent', 'sort_order', 'created_at']
    list_editable = ['sort_order']
    search_fields = ['name', 'user__username']


admin.site.register(AIPromptCategory, PromptCategoryAdmin)
