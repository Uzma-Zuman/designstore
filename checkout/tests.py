from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from designs.models import Design, Category
from .models import Order, OrderItem, Payment, Invoice


class CheckoutTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='buyer', password='pass123')
        self.cat = Category.objects.create(name='UI Kits', slug='ui-kits')
        self.design = Design.objects.create(
            title='Premium UI Kit', slug='premium-ui-kit', category=self.cat,
            description='A premium kit', price=39.99, type='premium', is_active=True,
        )

    def test_cart_view_empty(self):
        r = self.client.get(reverse('cart:cart_view'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'empty')

    def test_cart_add(self):
        r = self.client.get(reverse('cart:cart_add', args=[self.design.id]))
        self.assertRedirects(r, reverse('cart:cart_view'))

    def test_cart_add_then_view(self):
        self.client.get(reverse('cart:cart_add', args=[self.design.id]))
        r = self.client.get(reverse('cart:cart_view'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Premium UI Kit')

    def test_cart_remove(self):
        self.client.get(reverse('cart:cart_add', args=[self.design.id]))
        r = self.client.get(reverse('cart:cart_remove', args=[self.design.id]))
        self.assertRedirects(r, reverse('cart:cart_view'))

    def test_checkout_requires_login(self):
        r = self.client.get(reverse('checkout:checkout_view'))
        self.assertNotEqual(r.status_code, 200)

    def test_checkout_requires_cart(self):
        self.client.login(username='buyer', password='pass123')
        r = self.client.get(reverse('checkout:checkout_view'))
        self.assertRedirects(r, reverse('cart:cart_view'))

    def test_checkout_with_cart(self):
        self.client.login(username='buyer', password='pass123')
        self.client.get(reverse('cart:cart_add', args=[self.design.id]))
        r = self.client.get(reverse('checkout:checkout_view'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Premium UI Kit')

    def test_process_checkout(self):
        self.client.login(username='buyer', password='pass123')
        self.client.get(reverse('cart:cart_add', args=[self.design.id]))
        r = self.client.post(reverse('checkout:process_checkout'), {
            'payment_method': 'dev',
            'billing_name': 'Test Buyer',
            'billing_email': 'buyer@test.com',
        })
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Order.objects.filter(user=self.user).count(), 1)
        order = Order.objects.get(user=self.user)
        self.assertEqual(order.status, 'completed')
        self.assertEqual(Payment.objects.filter(order=order).count(), 1)
        self.assertEqual(Invoice.objects.filter(order=order).count(), 1)

    def test_order_success(self):
        self.client.login(username='buyer', password='pass123')
        order = Order.objects.create(user=self.user, subtotal=39.99, total=39.99, status='completed')
        r = self.client.get(reverse('checkout:order_success', args=[order.id]))
        self.assertEqual(r.status_code, 200)

    def test_order_success_wrong_user(self):
        other = User.objects.create_user(username='other', password='pass123')
        self.client.login(username='buyer', password='pass123')
        order = Order.objects.create(user=other, subtotal=10, total=10)
        r = self.client.get(reverse('checkout:order_success', args=[order.id]))
        self.assertEqual(r.status_code, 404)
