from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Blog, BlogCategory, Comment


class BlogTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='author', password='pass123')
        self.cat = BlogCategory.objects.create(name='Design Tips', slug='design-tips')
        self.post = Blog.objects.create(
            title='How to Design', slug='how-to-design', category=self.cat,
            author=self.user, content='Great content here', is_published=True,
        )
        self.draft = Blog.objects.create(
            title='Draft Post', slug='draft-post', author=self.user,
            content='Not published yet', is_published=False,
        )

    def test_blog_list(self):
        r = self.client.get(reverse('blog:blog_list'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'How to Design')
        self.assertNotContains(r, 'Draft Post')

    def test_blog_detail(self):
        r = self.client.get(reverse('blog:blog_detail', args=['how-to-design']))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Great content here')

    def test_blog_detail_404_draft(self):
        r = self.client.get(reverse('blog:blog_detail', args=['draft-post']))
        self.assertEqual(r.status_code, 404)

    def test_blog_category_filter(self):
        r = self.client.get(reverse('blog:blog_list') + '?category=design-tips')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'How to Design')

    def test_add_comment_requires_login(self):
        r = self.client.post(reverse('blog:add_comment', args=['how-to-design']), {'text': 'Nice post!'})
        self.assertNotEqual(r.status_code, 200)

    def test_add_comment(self):
        self.client.login(username='author', password='pass123')
        r = self.client.post(reverse('blog:add_comment', args=['how-to-design']), {'text': 'Great article!'})
        self.assertRedirects(r, reverse('blog:blog_detail', args=['how-to-design']))
        self.assertTrue(Comment.objects.filter(blog=self.post, user=self.user).exists())

    def test_get_absolute_url(self):
        self.assertIn('how-to-design', self.post.get_absolute_url())

    def test_model_str(self):
        self.assertEqual(str(self.post), 'How to Design')
