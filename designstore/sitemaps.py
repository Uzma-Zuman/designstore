from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from designs.models import Design, Category
from blog.models import Blog
from ai_generator.models import AIDesign


class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = 'weekly'

    def items(self):
        return [
            'core:home', 'core:about', 'core:pricing', 'core:contact',
            'core:custom_design', 'core:categories', 'core:privacy', 'core:terms',
            'designs:design_list', 'blog:blog_list', 'subscription:plans',
            'subscription:dashboard', 'ai_generator:home',
        ]

    def location(self, item):
        return reverse(item)


class DesignSitemap(Sitemap):
    changefreq = 'daily'
    priority = 0.9

    def items(self):
        return Design.objects.filter(is_active=True).select_related('category')

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse('designs:design_detail', args=[obj.id])


class CategorySitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.7

    def items(self):
        return Category.objects.filter(is_active=True)

    def location(self, obj):
        return reverse('designs:category_detail', args=[obj.slug])


class BlogSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.8

    def items(self):
        return Blog.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse('blog:blog_detail', args=[obj.slug])


class AIDesignSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.6

    def items(self):
        return AIDesign.objects.filter(status='completed').select_related('user')[:500]

    def lastmod(self, obj):
        return obj.updated_at


sitemaps = {
    'static': StaticViewSitemap,
    'designs': DesignSitemap,
    'categories': CategorySitemap,
    'blog': BlogSitemap,
    'ai_designs': AIDesignSitemap,
}
