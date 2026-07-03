from django.db import models
from django.contrib.auth.models import User


# ================= BLOG CATEGORY =================

class BlogCategory(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = 'Blog categories'
        ordering = ['name']

    def __str__(self):
        return self.name


# ================= BLOG POST =================

class Blog(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    category = models.ForeignKey(BlogCategory, on_delete=models.SET_NULL, null=True, related_name='blogs')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blogs')
    content = models.TextField()
    excerpt = models.TextField(max_length=500, blank=True)
    featured_image = models.ImageField(upload_to='blog/', blank=True, null=True)
    tags = models.CharField(max_length=500, blank=True, help_text='Comma-separated tags')
    seo_title = models.CharField(max_length=200, blank=True, help_text='Custom <title> tag (defaults to blog title)')
    seo_description = models.TextField(blank=True, help_text='Meta description (defaults to excerpt)')
    seo_keywords = models.CharField(max_length=500, blank=True, help_text='Comma-separated focus keywords')
    og_image = models.ImageField(upload_to='blog/og/', blank=True, null=True, help_text='Open Graph image (defaults to featured_image)')
    canonical_url = models.URLField(blank=True, help_text='Custom canonical URL')
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-published_at', '-created_at']
        verbose_name_plural = 'Blog posts'

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('blog:blog_detail', args=[self.slug])

    def __str__(self):
        return self.title


# ================= COMMENT =================

class Comment(models.Model):
    blog = models.ForeignKey(Blog, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} on {self.blog.title}'
