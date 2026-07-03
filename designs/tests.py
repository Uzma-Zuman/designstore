from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Design, Category, Tag, Review, Download, Wishlist


class DesignModelTest(TestCase):
    def setUp(self):
        self.cat = Category.objects.create(name='Dashboards', slug='dashboards')
        self.design = Design.objects.create(
            title='Test Design', slug='test-design', category=self.cat,
            description='A test design', price=29.99, type='premium',
        )

    def test_design_str(self):
        self.assertEqual(str(self.design), 'Test Design')

    def test_design_defaults(self):
        self.assertTrue(self.design.is_active)
        self.assertFalse(self.design.is_featured)
        self.assertEqual(self.design.downloads, 0)
        self.assertEqual(self.design.rating_avg, 0)

    def test_get_absolute_url(self):
        url = self.design.get_absolute_url()
        self.assertIn(str(self.design.id), url)

    def test_category_str(self):
        self.assertEqual(str(self.cat), 'Dashboards')

    def test_category_get_absolute_url(self):
        self.assertIn('dashboards', self.cat.get_absolute_url())


class DesignViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='pass123')
        self.cat = Category.objects.create(name='Dashboards', slug='dashboards', is_active=True)
        self.design = Design.objects.create(
            title='Dashboard Pro', slug='dashboard-pro', category=self.cat,
            description='Premium dashboard', price=49, type='premium', is_active=True,
        )
        self.free_design = Design.objects.create(
            title='Free Kit', slug='free-kit', category=self.cat,
            description='Free design', price=0, type='free', is_active=True,
        )

    def test_design_list(self):
        r = self.client.get(reverse('designs:design_list'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Dashboard Pro')
        self.assertContains(r, 'Free Kit')

    def test_design_detail(self):
        r = self.client.get(reverse('designs:design_detail', args=[self.design.id]))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Dashboard Pro')

    def test_design_detail_404(self):
        r = self.client.get(reverse('designs:design_detail', args=[999]))
        self.assertEqual(r.status_code, 404)

    def test_category_detail(self):
        r = self.client.get(reverse('designs:category_detail', args=['dashboards']))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Dashboard Pro')

    def test_wishlist_toggle_add(self):
        self.client.login(username='testuser', password='pass123')
        r = self.client.post(reverse('designs:wishlist_toggle', args=[self.design.id]))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['status'], 'added')
        self.assertTrue(Wishlist.objects.filter(user=self.user, design=self.design).exists())

    def test_wishlist_toggle_remove(self):
        self.client.login(username='testuser', password='pass123')
        Wishlist.objects.create(user=self.user, design=self.design)
        r = self.client.post(reverse('designs:wishlist_toggle', args=[self.design.id]))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['status'], 'removed')
        self.assertFalse(Wishlist.objects.filter(user=self.user, design=self.design).exists())

    def test_wishlist_requires_login(self):
        r = self.client.post(reverse('designs:wishlist_toggle', args=[self.design.id]))
        self.assertEqual(r.status_code, 302)

    def test_add_review(self):
        self.client.login(username='testuser', password='pass123')
        r = self.client.post(reverse('designs:add_review', args=[self.design.id]), {
            'rating': 5, 'text': 'Great design!',
        })
        self.assertRedirects(r, reverse('designs:design_detail', args=[self.design.id]))
        self.assertTrue(Review.objects.filter(user=self.user, design=self.design).exists())

    def test_add_review_invalid_rating(self):
        self.client.login(username='testuser', password='pass123')
        r = self.client.post(reverse('designs:add_review', args=[self.design.id]), {
            'rating': 6, 'text': 'Test',
        })
        self.assertRedirects(r, reverse('designs:design_detail', args=[self.design.id]))

    def test_download_free(self):
        self.client.login(username='testuser', password='pass123')
        self.free_design.figma_link = 'https://figma.com/test'
        self.free_design.save()
        r = self.client.get(reverse('designs:download_design', args=[self.free_design.id]))
        self.assertEqual(r.status_code, 302)
        self.assertTrue(Download.objects.filter(user=self.user, design=self.free_design).exists())

    def test_download_requires_login(self):
        r = self.client.get(reverse('designs:download_design', args=[self.free_design.id]))
        self.assertEqual(r.status_code, 302)

    def test_search_page(self):
        r = self.client.get(reverse('designs:search') + '?q=dashboard')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Dashboard Pro')

    def test_search_empty(self):
        r = self.client.get(reverse('designs:search') + '?q=xyznonexistent')
        self.assertEqual(r.status_code, 200)

    def test_live_search(self):
        r = self.client.get(reverse('designs:live_search') + '?q=dash')
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn('designs', data)
