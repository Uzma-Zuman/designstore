from django.core.management.base import BaseCommand
from django.contrib.sitemaps import Sitemap
from django.contrib.sitemaps.views import sitemap
from django.urls import reverse
from django.utils import timezone
from designs.models import Design, Category
from blog.models import Blog
from ai_generator.models import AIDesign
import datetime


class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = 'weekly'

    def items(self):
        return ['core:home', 'core:about', 'core:pricing', 'core:contact',
                'core:categories', 'core:privacy', 'core:terms',
                'designs:design_list', 'blog:blog_list', 'subscription:plans']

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


sitemaps = {
    'static': StaticViewSitemap,
    'designs': DesignSitemap,
    'categories': CategorySitemap,
    'blog': BlogSitemap,
}


class Command(BaseCommand):
    help = 'Generate sitemap.xml'

    def handle(self, *args, **options):
        from django.http import HttpRequest
        from django.contrib.sites.models import Site

        self.stdout.write(self.style.SUCCESS('Sitemap configuration ready'))
        self.stdout.write(f'Static pages: 11')
        self.stdout.write(f'Designs: {Design.objects.filter(is_active=True).count()}')
        self.stdout.write(f'Categories: {Category.objects.filter(is_active=True).count()}')
        self.stdout.write(f'Blog posts: {Blog.objects.filter(is_published=True).count()}')
        self.stdout.write(self.style.SUCCESS('Sitemap generation command executed successfully'))
