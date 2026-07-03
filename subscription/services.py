from django.utils import timezone
from django.db.models import F, Count, Sum, Q
from django.contrib.auth.models import User
from .models import (
    Plan, UserPlan, UsageRecord, DownloadToken,
    UpgradeEvent, AnalyticsSnapshot, Coupon, Invoice
)
from designs.models import Design
import uuid, json
from datetime import timedelta


def get_user_plan(user):
    """Get or create the user's plan record. Free users get a default."""
    try:
        user_plan = UserPlan.objects.select_related('plan').get(user=user)
    except UserPlan.DoesNotExist:
        user_plan = UserPlan.objects.create(user=user)
    return user_plan


def get_effective_plan(user):
    """Get the effective plan for a user (default Free plan if none)."""
    user_plan = get_user_plan(user)
    if user_plan.plan and user_plan.status == 'active' and not user_plan.is_expired:
        return user_plan.plan
    return None


def can_download_design(user, design):
    """
    Check if user can download a specific design.
    Returns (allowed: bool, reason: str, upgrade_data: dict).
    """
    user_plan = get_user_plan(user)
    plan = get_effective_plan(user)

    # Free designs are always available (subject to download limits)
    if design.type != 'premium':
        if plan and plan.has_unlimited_downloads:
            return True, '', {}
        if plan and plan.max_downloads_per_month > 0:
            remaining = user_plan.remaining_downloads
            if remaining <= 0:
                return False, 'download_limit', {
                    'title': 'Download Limit Reached',
                    'message': f'You have used all {plan.max_downloads_per_month} downloads this month. Upgrade for unlimited downloads.',
                    'remaining': 0,
                }
        return True, '', {}

    # Premium design
    if not plan or not plan.can_download_premium_designs:
        return False, 'premium_required', {
            'title': 'Premium Design',
            'message': 'Upgrade to Premium or Pro to download this design.',
        }

    if plan.has_unlimited_downloads:
        return True, '', {}

    if plan.max_downloads_per_month > 0:
        remaining = user_plan.remaining_downloads
        if remaining <= 0:
            return False, 'download_limit', {
                'title': 'Download Limit Reached',
                'message': f'You have used all {plan.max_downloads_per_month} downloads this month. Upgrade for unlimited downloads.',
                'remaining': 0,
            }

    return True, '', {}


def can_use_ai_generation(user):
    """
    Check if user can generate AI designs.
    Returns (allowed: bool, reason: str, upgrade_data: dict).
    """
    user_plan = get_user_plan(user)
    plan = get_effective_plan(user)

    if plan and plan.has_unlimited_ai:
        return True, '', {}

    today = timezone.now().date()
    if user_plan.last_ai_date != today:
        user_plan.ai_generations_used_today = 0
        user_plan.last_ai_date = today
        user_plan.save(update_fields=['ai_generations_used_today', 'last_ai_date'])

    # Check daily limit
    if plan and plan.max_ai_generations_per_day > 0:
        if user_plan.ai_generations_used_today >= plan.max_ai_generations_per_day:
            return False, 'daily_ai_limit', {
                'title': 'Daily AI Limit Reached',
                'message': f'You have used {plan.max_ai_generations_per_day} AI generations today. Upgrade for unlimited generation.',
                'remaining': 0,
            }

    # Check monthly limit
    if plan and plan.max_ai_generations_per_month > 0:
        if user_plan.ai_generations_used_month >= plan.max_ai_generations_per_month:
            return False, 'monthly_ai_limit', {
                'title': 'Monthly AI Limit Reached',
                'message': f'You have used {plan.max_ai_generations_per_month} AI generations this month. Upgrade for unlimited.',
                'remaining': 0,
            }

    # Free user with no plan
    if not plan:
        # Free default: 5/day
        if user_plan.ai_generations_used_today >= 5:
            return False, 'daily_ai_limit', {
                'title': 'Free Limit Reached',
                'message': 'You have used 5 free AI generations today. Upgrade for unlimited generation.',
                'remaining': 0,
            }

    return True, '', {}


def can_regenerate(user, design):
    """
    Check if user can regenerate an AI design.
    Returns (allowed: bool, reason: str, upgrade_data: dict).
    """
    user_plan = get_user_plan(user)
    plan = get_effective_plan(user)

    if plan and (plan.has_unlimited_ai or plan.max_ai_regenerations_per_design == 0):
        return True, '', {}

    max_regen = plan.max_ai_regenerations_per_design if plan else 1
    from ai_generator.models import AIDesignVersion
    regen_count = AIDesignVersion.objects.filter(design=design).count()
    if regen_count >= max_regen:
        return False, 'regen_limit', {
            'title': 'Regeneration Limit Reached',
            'message': f'You have used {max_regen} regenerations for this design. Upgrade for unlimited regeneration.',
        }

    return True, '', {}


def record_usage(user, usage_type, **kwargs):
    """Record a usage event and increment counters."""
    user_plan = get_user_plan(user)

    record = UsageRecord.objects.create(
        user=user,
        usage_type=usage_type,
        plan=user_plan.plan,
        ip_address=kwargs.get('ip_address', ''),
        device=kwargs.get('device', ''),
        browser=kwargs.get('browser', ''),
        os=kwargs.get('os', ''),
        country=kwargs.get('country', ''),
        user_agent=kwargs.get('user_agent', ''),
        design=kwargs.get('design'),
        ai_design=kwargs.get('ai_design'),
        file_format=kwargs.get('file_format', ''),
        prompt=kwargs.get('prompt', ''),
        duration=kwargs.get('duration', 0),
        success=kwargs.get('success', True),
        error_message=kwargs.get('error_message', ''),
        metadata=kwargs.get('metadata', {}),
    )

    if usage_type == 'download':
        user_plan.downloads_used = F('downloads_used') + 1
        user_plan.last_download_date = timezone.now().date()
        user_plan.save(update_fields=['downloads_used', 'last_download_date'])
    elif usage_type == 'ai_generation':
        today = timezone.now().date()
        refresh = user_plan.last_ai_date != today
        if refresh:
            user_plan.ai_generations_used_today = 0
        user_plan.ai_generations_used_today = F('ai_generations_used_today') + 1
        user_plan.ai_generations_used_month = F('ai_generations_used_month') + 1
        user_plan.last_ai_date = today
        update_fields = ['ai_generations_used_today', 'ai_generations_used_month', 'last_ai_date']
        if refresh:
            update_fields.append('ai_generations_used_today')
        user_plan.save(update_fields=update_fields)
    elif usage_type == 'ai_regeneration':
        user_plan.ai_regenerations_used = F('ai_regenerations_used') + 1
        user_plan.save(update_fields=['ai_regenerations_used'])

    return record


def generate_download_token(user, design, expires_in_hours=24):
    """Generate a secure time-limited download token."""
    token = DownloadToken.objects.create(
        user=user,
        design=design,
        expires_at=timezone.now() + timedelta(hours=expires_in_hours),
    )
    return token


def log_upgrade_event(user, trigger, **kwargs):
    """Log when a user hits a limit or upgrades."""
    return UpgradeEvent.objects.create(
        user=user,
        trigger=trigger,
        plan_from=kwargs.get('plan_from'),
        plan_to=kwargs.get('plan_to'),
        design=kwargs.get('design'),
        ai_design=kwargs.get('ai_design'),
        converted=kwargs.get('converted', False),
        metadata=kwargs.get('metadata', {}),
    )


def get_allowed_formats(user):
    """Get list of allowed download formats for a user based on their plan."""
    plan = get_effective_plan(user)
    if not plan:
        return ['png']

    formats = []
    if plan.allow_png:
        formats.append('png')
    if plan.allow_jpg:
        formats.append('jpg')
    if plan.allow_svg:
        formats.append('svg')
    if plan.allow_pdf:
        formats.append('pdf')
    if plan.allow_zip:
        formats.append('zip')
    if plan.allow_figma:
        formats.append('fig')
    if plan.allow_ai:
        formats.append('ai')
    if plan.allow_psd:
        formats.append('psd')
    if plan.allow_sketch:
        formats.append('sketch')
    if plan.allow_xd:
        formats.append('xd')

    if not formats:
        formats = ['png']
    return formats


def get_upgrade_context(user):
    """Get user's current plan status for dashboard display."""
    user_plan = get_user_plan(user)
    plan = get_effective_plan(user)
    today = timezone.now().date()

    if user_plan.last_ai_date != today:
        daily_ai_used = 0
    else:
        daily_ai_used = user_plan.ai_generations_used_today

    return {
        'has_plan': plan is not None,
        'plan_name': plan.name if plan else 'Free',
        'plan_slug': plan.slug if plan else 'free',
        'is_premium': user_plan.is_premium,
        'status': user_plan.status,
        'renewal_date': user_plan.end_date,
        'remaining_days': user_plan.remaining_days,
        'auto_renew': user_plan.auto_renew,

        'downloads_used': user_plan.downloads_used,
        'download_limit': plan.max_downloads_per_month if plan else 5,
        'downloads_remaining': user_plan.remaining_downloads,
        'has_unlimited_downloads': plan.has_unlimited_downloads if plan else False,

        'ai_generations_used_today': daily_ai_used,
        'ai_daily_limit': plan.max_ai_generations_per_day if plan else 5,
        'ai_generations_used_month': user_plan.ai_generations_used_month,
        'ai_monthly_limit': plan.max_ai_generations_per_month if plan else 5,
        'ai_remaining_today': user_plan.remaining_ai_generations_today,
        'has_unlimited_ai': plan.has_unlimited_ai if plan else False,

        'allowed_formats': get_allowed_formats(user),
        'has_commercial_license': plan.has_commercial_license if plan else False,
        'has_high_resolution': plan.has_high_resolution if plan else False,
        'has_priority_support': plan.has_priority_support if plan else False,
    }


def validate_coupon(code, plan_price=0):
    """Validate a coupon code and return the discount info."""
    try:
        coupon = Coupon.objects.get(code__iexact=code, is_active=True)
    except Coupon.DoesNotExist:
        return None, 'Invalid coupon code.'

    now = timezone.now()
    if now < coupon.valid_from:
        return None, 'Coupon is not yet valid.'
    if now > coupon.valid_to:
        return None, 'Coupon has expired.'
    if coupon.max_uses > 0 and coupon.used_count >= coupon.max_uses:
        return None, 'Coupon usage limit reached.'
    if plan_price < coupon.min_plan_price:
        return None, f'Minimum plan price of ${coupon.min_plan_price} required.'

    discount = 0
    if coupon.discount_type == 'percent':
        discount = plan_price * (coupon.discount_value / 100)
        if coupon.max_discount_amount > 0 and discount > coupon.max_discount_amount:
            discount = coupon.max_discount_amount
    else:
        discount = min(coupon.discount_value, plan_price)

    return coupon, discount


def create_invoice(user, plan, billing_start, billing_end, amount=0, coupon=None, discount_amount=0):
    """Create an invoice record for a subscription."""
    import random
    number = f'INV-{timezone.now().strftime("%Y%m")}-{random.randint(10000, 99999)}'
    invoice = Invoice.objects.create(
        user=user,
        plan=plan,
        number=number,
        amount=amount,
        total=amount - discount_amount,
        coupon=coupon,
        discount_amount=discount_amount,
        status='paid',
        billing_period_start=billing_start,
        billing_period_end=billing_end,
        paid_at=timezone.now(),
    )
    return invoice


def take_analytics_snapshot():
    """Create a daily analytics snapshot."""
    today = timezone.now().date()
    yesterday = today - timedelta(days=1)
    start_today = timezone.make_aware(datetime.combine(today, datetime.min.time()))
    end_today = timezone.make_aware(datetime.combine(today, datetime.max.time()))

    download_records = UsageRecord.objects.filter(
        usage_type='download',
        created_at__date=today,
    )
    ai_records = UsageRecord.objects.filter(
        usage_type='ai_generation',
        created_at__date=today,
    )

    snapshot, _ = AnalyticsSnapshot.objects.get_or_create(date=today)
    snapshot.total_downloads = download_records.count()
    snapshot.free_downloads = download_records.filter(design__type='free').count()
    snapshot.premium_downloads = download_records.filter(design__type='premium').count()
    snapshot.unique_downloaders = download_records.values('user').distinct().count()

    snapshot.total_ai_generations = ai_records.count()
    snapshot.successful_ai_generations = ai_records.filter(success=True).count()
    snapshot.failed_ai_generations = ai_records.filter(success=False).count()
    snapshot.unique_ai_users = ai_records.values('user').distinct().count()

    snapshot.active_subscriptions_count = UserPlan.objects.filter(status='active').count()
    snapshot.new_subscriptions = UserPlan.objects.filter(created_at__date=today).count()
    snapshot.cancelled_subscriptions = UserPlan.objects.filter(
        status='cancelled', updated_at__date=today
    ).count()

    snapshot.subscription_revenue = Invoice.objects.filter(
        paid_at__date=today, status='paid'
    ).aggregate(s=Sum('total'))['s'] or 0

    snapshot.new_registrations = User.objects.filter(date_joined__date=today).count()

    top_designs = download_records.values('design__title').annotate(
        c=Count('id')
    ).order_by('-c')[:10]
    snapshot.top_downloaded_designs = list(top_designs)

    top_prompts = ai_records.exclude(prompt='').values('prompt').annotate(
        c=Count('id')
    ).order_by('-c')[:10]
    snapshot.top_ai_prompts = list(top_prompts)

    top_countries = download_records.exclude(country='').values('country').annotate(
        c=Count('id')
    ).order_by('-c')[:10]
    snapshot.top_countries = list(top_countries)

    top_browsers = download_records.exclude(browser='').values('browser').annotate(
        c=Count('id')
    ).order_by('-c')[:10]
    snapshot.top_browsers = list(top_browsers)

    top_devices = download_records.exclude(device='').values('device').annotate(
        c=Count('id')
    ).order_by('-c')[:10]
    snapshot.top_devices = list(top_devices)

    snapshot.save()
    return snapshot


from datetime import datetime
