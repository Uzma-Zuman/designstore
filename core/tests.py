from django.test import TestCase, Client
from django.urls import reverse


class CoreViewsTest(TestCase):
    def setUp(self):
        self.client = Client()

    def test_home(self):
        r = self.client.get(reverse('core:home'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'DesignStore')

    def test_about(self):
        r = self.client.get(reverse('core:about'))
        self.assertEqual(r.status_code, 200)

    def test_pricing(self):
        r = self.client.get(reverse('core:pricing'))
        self.assertEqual(r.status_code, 200)

    def test_contact(self):
        r = self.client.get(reverse('core:contact'))
        self.assertEqual(r.status_code, 200)

    def test_custom_design(self):
        r = self.client.get(reverse('core:custom_design'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Custom Design Request')

    def test_sitemap(self):
        r = self.client.get('/sitemap.xml')
        self.assertEqual(r.status_code, 200)

    def test_robots(self):
        r = self.client.get('/robots.txt')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'sitemap.xml')

    def test_privacy(self):
        r = self.client.get(reverse('core:privacy'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Privacy Policy')

    def test_terms(self):
        r = self.client.get(reverse('core:terms'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Terms of Service')

    def test_categories_page(self):
        r = self.client.get(reverse('core:categories'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Categories')

    def test_error_404(self):
        r = self.client.get('/nonexistent-page-xyz/')
        self.assertEqual(r.status_code, 404)
