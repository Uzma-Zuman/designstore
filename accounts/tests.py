from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Profile, Notification


class ProfileModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='pass123')

    def test_profile_created_on_user_creation(self):
        self.assertTrue(Profile.objects.filter(user=self.user).exists())

    def test_profile_str(self):
        self.assertEqual(str(self.user.profile), 'testuser')

    def test_profile_defaults(self):
        p = self.user.profile
        self.assertFalse(p.is_premium)
        self.assertFalse(p.email_verified)
        self.assertEqual(p.bio, '')


class AuthViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='pass123', email='test@test.com')

    def test_login_page(self):
        r = self.client.get(reverse('accounts:login'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Login')

    def test_login_success(self):
        r = self.client.post(reverse('accounts:login'), {'username': 'testuser', 'password': 'pass123'})
        self.assertRedirects(r, reverse('accounts:dashboard'))

    def test_login_failure(self):
        r = self.client.post(reverse('accounts:login'), {'username': 'testuser', 'password': 'wrong'})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Invalid')

    def test_register_page(self):
        r = self.client.get(reverse('accounts:register'))
        self.assertEqual(r.status_code, 200)

    def test_register_success(self):
        r = self.client.post(reverse('accounts:register'), {
            'username': 'newuser', 'password': 'ComplexPass1!', 'confirm_password': 'ComplexPass1!',
            'email': 'new@test.com',
        })
        self.assertEqual(r.status_code, 302)

    def test_logout(self):
        self.client.login(username='testuser', password='pass123')
        r = self.client.get(reverse('accounts:logout'))
        self.assertEqual(r.status_code, 302)

    def test_dashboard_requires_login(self):
        r = self.client.get(reverse('accounts:dashboard'))
        self.assertNotEqual(r.status_code, 200)

    def test_dashboard_authenticated(self):
        self.client.login(username='testuser', password='pass123')
        r = self.client.get(reverse('accounts:dashboard'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Dashboard')

    def test_profile_update_requires_login(self):
        r = self.client.get(reverse('accounts:profile_update'))
        self.assertNotEqual(r.status_code, 200)

    def test_notification_list_requires_login(self):
        r = self.client.get(reverse('accounts:notification_list'))
        self.assertNotEqual(r.status_code, 200)

    def test_notification_list_authenticated(self):
        self.client.login(username='testuser', password='pass123')
        r = self.client.get(reverse('accounts:notification_list'))
        self.assertEqual(r.status_code, 200)

    def test_notification_data(self):
        self.client.login(username='testuser', password='pass123')
        r = self.client.get(reverse('accounts:notification_data'))
        self.assertEqual(r.status_code, 200)
        self.assertIn('notifications', r.json())

    def test_mark_notification_read(self):
        n = Notification.objects.create(user=self.user, type='test', message='Test')
        self.client.login(username='testuser', password='pass123')
        r = self.client.post(reverse('accounts:mark_notification_read', args=[n.id]))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['status'], 'ok')
        n.refresh_from_db()
        self.assertTrue(n.is_read)

    def test_mark_all_read(self):
        Notification.objects.create(user=self.user, type='test', message='A')
        Notification.objects.create(user=self.user, type='test', message='B')
        self.client.login(username='testuser', password='pass123')
        r = self.client.post(reverse('accounts:mark_notification_read', args=[0]))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Notification.objects.filter(user=self.user, is_read=False).count(), 0)


class PasswordResetTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='pass123', email='test@test.com')

    def test_password_reset_page(self):
        r = self.client.get(reverse('accounts:password_reset'))
        self.assertEqual(r.status_code, 200)

    def test_password_reset_submit(self):
        r = self.client.post(reverse('accounts:password_reset'), {'email': 'test@test.com'})
        self.assertRedirects(r, reverse('accounts:password_reset_done'))
