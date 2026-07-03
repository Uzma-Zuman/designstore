import json
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from designs.models import Design
from .models import Order, OrderItem, Payment, Invoice

try:
    import stripe
    stripe.api_key = settings.STRIPE_SECRET_KEY
    HAS_STRIPE = True
except (ImportError, AttributeError):
    HAS_STRIPE = False


CART_SESSION_KEY = 'cart'


def _get_cart(request):
    return request.session.get(CART_SESSION_KEY, {})


def _save_cart(request, cart):
    request.session[CART_SESSION_KEY] = cart
    request.session.modified = True


# ================= CART =================

def cart_add(request, design_id):
    design = get_object_or_404(Design, id=design_id, is_active=True)
    cart = _get_cart(request)
    str_id = str(design_id)
    if str_id in cart:
        cart[str_id]['qty'] += 1
    else:
        cart[str_id] = {
            'qty': 1,
            'price': str(design.price),
            'title': design.title,
            'type': design.type,
        }
    _save_cart(request, cart)
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'status': 'ok', 'cart_count': len(cart)})
    return redirect('cart:cart_view')


def cart_remove(request, design_id):
    cart = _get_cart(request)
    cart.pop(str(design_id), None)
    _save_cart(request, cart)
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'status': 'ok', 'cart_count': len(cart)})
    return redirect('cart:cart_view')


def cart_view(request):
    cart = _get_cart(request)
    items = []
    total = Decimal('0')
    for str_id, data in cart.items():
        try:
            design = Design.objects.get(id=int(str_id), is_active=True)
        except Design.DoesNotExist:
            continue
        price = Decimal(data['price'])
        qty = data['qty']
        subtotal = price * qty
        total += subtotal
        items.append({
            'design': design,
            'qty': qty,
            'price': price,
            'subtotal': subtotal,
        })
    context = {
        'cart_items': items,
        'cart_total': total,
        'cart_count': len(cart),
    }
    return render(request, 'checkout/cart.html', context)


# ================= CHECKOUT =================

@login_required
def checkout_view(request):
    cart = _get_cart(request)
    if not cart:
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart:cart_view')

    items = []
    total = Decimal('0')
    for str_id, data in cart.items():
        try:
            design = Design.objects.get(id=int(str_id), is_active=True)
        except Design.DoesNotExist:
            continue
        price = Decimal(data['price'])
        qty = data['qty']
        subtotal = price * qty
        total += subtotal
        items.append({'design': design, 'qty': qty, 'price': price, 'subtotal': subtotal})

    context = {
        'cart_items': items,
        'cart_total': total,
        'cart_count': len(cart),
        'stripe_pk': getattr(settings, 'STRIPE_PUBLISHABLE_KEY', ''),
        'has_stripe': HAS_STRIPE,
    }
    return render(request, 'checkout/checkout.html', context)


@login_required
def process_checkout(request):
    if request.method != 'POST':
        return redirect('checkout:checkout_view')

    cart = _get_cart(request)
    if not cart:
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart:cart_view')

    payment_method = request.POST.get('payment_method', 'dev')
    billing_name = request.POST.get('billing_name', '')
    billing_email = request.POST.get('billing_email', request.user.email)
    notes = request.POST.get('notes', '')

    if not billing_name:
        messages.error(request, 'Billing name is required.')
        return redirect('checkout:checkout_view')

    items = []
    total = Decimal('0')
    for str_id, data in cart.items():
        try:
            design = Design.objects.get(id=int(str_id), is_active=True)
        except Design.DoesNotExist:
            continue
        price = Decimal(data['price'])
        qty = data['qty']
        subtotal = price * qty
        total += subtotal
        items.append({'design': design, 'price': price, 'qty': qty})

    order = Order.objects.create(
        user=request.user,
        subtotal=total,
        discount=Decimal('0'),
        total=total,
        status='pending',
        payment_method=payment_method,
        billing_name=billing_name,
        billing_email=billing_email,
        notes=notes,
    )

    for item in items:
        OrderItem.objects.create(
            order=order,
            design=item['design'],
            price=item['price'],
        )

    if payment_method == 'stripe' and HAS_STRIPE:
        try:
            intent = stripe.PaymentIntent.create(
                amount=int(total * 100),
                currency='usd',
                metadata={'order_id': order.id},
            )
            payment = Payment.objects.create(
                order=order,
                amount=total,
                method='stripe',
                transaction_id=intent.id,
                status='pending',
            )
            request.session['payment_intent_id'] = intent.id
            request.session['order_id'] = order.id
            return JsonResponse({'requires_action': True, 'client_secret': intent.client_secret, 'order_id': order.id})
        except Exception as e:
            Payment.objects.create(
                order=order,
                amount=total,
                method='stripe',
                status='failed',
            )
            order.status = 'cancelled'
            order.save()
            messages.error(request, f'Payment failed: {e}')
            return redirect('checkout:checkout_view')
    else:
        Payment.objects.create(
            order=order,
            amount=total,
            method=payment_method,
            transaction_id=f'DEV-{order.id}',
            status='completed',
        )
        order.status = 'completed'
        order.save()

        Invoice.objects.create(
            order=order,
            number=f'INV-{order.id:06d}',
        )

    _save_cart(request, {})
    messages.success(request, 'Order placed successfully!')
    return redirect('checkout:order_success', order_id=order.id)


# ================= ORDER SUCCESS =================

@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'checkout/order_success.html', {'order': order})


# ================= STRIPE WEBHOOK =================

@login_required
def stripe_webhook(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        payload = json.loads(request.body)
        event_type = payload.get('type', '')
        if event_type == 'payment_intent.succeeded':
            intent = payload['data']['object']
            order_id = intent.get('metadata', {}).get('order_id')
            if order_id:
                try:
                    order = Order.objects.get(id=order_id)
                    order.status = 'completed'
                    order.save()
                    Payment.objects.filter(order=order, transaction_id=intent['id']).update(status='completed')
                    Invoice.objects.get_or_create(
                        order=order,
                        defaults={'number': f'INV-{order.id:06d}'},
                    )
                except Order.DoesNotExist:
                    pass
        return JsonResponse({'status': 'ok'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
