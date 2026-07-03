from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import timedelta

from .models import Plan, UserPlan, Invoice, Coupon, UpgradeEvent
from .services import (
    get_user_plan, get_upgrade_context, validate_coupon, create_invoice,
    log_upgrade_event, get_allowed_formats
)


def plan_list(request):
    """Show all public plans for subscription."""
    plans = Plan.objects.filter(is_active=True, is_public=True)
    user_plan = None
    if request.user.is_authenticated:
        user_plan = get_user_plan(request.user)

    if request.GET.get('format') == 'json':
        data = []
        for plan in plans:
            data.append({
                'id': plan.id,
                'name': plan.name,
                'slug': plan.slug,
                'description': plan.description,
                'price_monthly': float(plan.price_monthly),
                'price_yearly': float(plan.price_yearly) if plan.price_yearly else None,
                'max_downloads_per_month': plan.max_downloads_per_month,
                'max_ai_generations_per_day': plan.max_ai_generations_per_day,
                'badge_text': plan.badge_text,
                'sort_order': plan.sort_order,
                'is_popular': plan.sort_order == 1,
                'has_unlimited_downloads': plan.has_unlimited_downloads,
                'has_unlimited_ai': plan.has_unlimited_ai,
                'can_download_premium_designs': plan.can_download_premium_designs,
            })
        return JsonResponse({'plans': data})

    context = {
        'plans': plans,
        'user_plan': user_plan,
        'active_section': 'plans',
    }
    return render(request, 'subscription/plans.html', context)


@login_required
def subscribe(request, plan_slug):
    """Subscribe/upgrade to a plan."""
    plan = get_object_or_404(Plan, slug=plan_slug, is_active=True)
    user_plan = get_user_plan(request.user)
    coupon_code = request.GET.get('coupon', '')
    discount = 0
    coupon = None
    coupon_error = ''

    if coupon_code:
        coupon, discount = validate_coupon(coupon_code, float(plan.price_monthly))
        if not coupon:
            messages.warning(request, discount)
            discount = 0

    total = float(plan.price_monthly) - discount

    if request.method == 'POST':
        action = request.POST.get('action', 'subscribe')

        if action == 'subscribe':
            billing_start = timezone.now()
            if plan.duration_days > 0:
                billing_end = billing_start + timedelta(days=plan.duration_days)
            else:
                billing_end = billing_start + timedelta(days=36525)

            old_plan = user_plan.plan

            user_plan.plan = plan
            user_plan.status = 'active'
            user_plan.start_date = billing_start
            user_plan.end_date = billing_end
            user_plan.billing_period_start = billing_start
            user_plan.billing_period_end = billing_end
            user_plan.save()

            if coupon and coupon.is_valid:
                coupon.used_count += 1
                coupon.save(update_fields=['used_count'])

            invoice = create_invoice(
                user=request.user,
                plan=plan,
                billing_start=billing_start,
                billing_end=billing_end,
                amount=plan.price_monthly,
                coupon=coupon,
                discount_amount=discount,
            )

            # Update Profile.is_premium for backward compatibility
            profile = request.user.profile
            profile.is_premium = True
            profile.premium_expiry = billing_end
            profile.save(update_fields=['is_premium', 'premium_expiry'])

            log_upgrade_event(
                request.user, 'manual',
                plan_from=old_plan, plan_to=plan,
                converted=True,
                metadata={'invoice_id': invoice.id, 'amount': str(total)},
            )

            messages.success(request, f'Successfully subscribed to {plan.name}!')
            return redirect('subscription:dashboard')

        elif action == 'validate_coupon':
            c, d = validate_coupon(coupon_code, float(plan.price_monthly))
            if c:
                return JsonResponse({'valid': True, 'discount': float(d), 'total': total})
            return JsonResponse({'valid': False, 'error': d})

    context = {
        'plan': plan,
        'user_plan': user_plan,
        'coupon_code': coupon_code,
        'discount': discount,
        'total': total,
        'active_section': 'plans',
    }
    return render(request, 'subscription/subscribe.html', context)


@login_required
@require_POST
def cancel_subscription(request):
    """Cancel the user's subscription."""
    user_plan = get_user_plan(request.user)
    if user_plan.status != 'active':
        messages.error(request, 'No active subscription to cancel.')
        return redirect('subscription:dashboard')

    user_plan.status = 'cancelled'
    user_plan.cancelled_at = timezone.now()
    user_plan.auto_renew = False
    user_plan.save(update_fields=['status', 'cancelled_at', 'auto_renew'])

    profile = request.user.profile
    profile.is_premium = False
    profile.save(update_fields=['is_premium'])

    messages.success(request, 'Subscription cancelled. You will retain access until the end of your billing period.')
    return redirect('subscription:dashboard')


@login_required
def dashboard(request):
    """User subscription dashboard showing plan details and usage."""
    context = get_upgrade_context(request.user)

    invoices = Invoice.objects.filter(user=request.user).order_by('-created_at')[:12]
    context['invoices'] = invoices

    upgrade_events = UpgradeEvent.objects.filter(user=request.user).order_by('-created_at')[:5]
    context['upgrade_events'] = upgrade_events

    plans = Plan.objects.filter(is_active=True, is_public=True)
    context['upgrade_plans'] = plans
    context['active_section'] = 'subscription'

    return render(request, 'subscription/dashboard.html', context)


@login_required
def usage_stats_api(request):
    """API endpoint for real-time usage stats."""
    context = get_upgrade_context(request.user)
    return JsonResponse(context)


@login_required
def check_download_access(request, design_id):
    """API: Check if user can download a specific design. Shows upgrade popup data."""
    from designs.models import Design
    from .services import can_download_design

    design = get_object_or_404(Design, id=design_id, is_active=True)
    allowed, reason, data = can_download_design(request.user, design)
    plans = Plan.objects.filter(is_active=True, is_public=True).values(
        'name', 'slug', 'price_monthly', 'badge_text'
    )

    return JsonResponse({
        'allowed': allowed,
        'reason': reason,
        'message': data.get('message', '') if not allowed else '',
        'upgrade_data': data if not allowed else {},
        'plans': list(plans),
    })


@login_required
def check_ai_access(request):
    """API: Check if user can use AI generation. Returns upgrade info."""
    from .services import can_use_ai_generation

    allowed, reason, data = can_use_ai_generation(request.user)
    plans = Plan.objects.filter(is_active=True, is_public=True).values(
        'name', 'slug', 'price_monthly', 'badge_text'
    )

    return JsonResponse({
        'allowed': allowed,
        'reason': reason,
        'message': data.get('message', '') if not allowed else '',
        'upgrade_data': data if not allowed else {},
        'plans': list(plans),
    })


@login_required
def allowed_formats_api(request):
    """API: Get allowed download formats for the current user."""
    formats = get_allowed_formats(request.user)
    return JsonResponse({'formats': formats})


@require_POST
@login_required
def apply_coupon_api(request):
    """API: Validate and apply a coupon code."""
    code = request.POST.get('code', '').strip()
    plan_slug = request.POST.get('plan_slug', '')
    if not code:
        return JsonResponse({'valid': False, 'error': 'Please enter a coupon code.'})

    try:
        plan = Plan.objects.get(slug=plan_slug, is_active=True)
        price = float(plan.price_monthly)
    except Plan.DoesNotExist:
        plan = None
        price = 0

    coupon, result = validate_coupon(code, price)
    if coupon:
        return JsonResponse({
            'valid': True,
            'code': coupon.code,
            'discount': float(result),
            'total': price - float(result),
            'discount_type': coupon.discount_type,
            'discount_value': float(coupon.discount_value),
        })
    return JsonResponse({'valid': False, 'error': result})
