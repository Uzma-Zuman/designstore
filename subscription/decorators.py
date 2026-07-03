from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.http import JsonResponse
from .services import can_download_design, can_use_ai_generation, get_effective_plan


def check_download_limit(view_func):
    """Decorator: check download limit before allowing download."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, 'Please login to download designs.')
            return redirect('accounts:login')

        from designs.models import Design
        design_id = kwargs.get('id') or kwargs.get('design_id')
        if design_id:
            design = Design.objects.filter(id=design_id, is_active=True).first()
            if design:
                allowed, reason, data = can_download_design(request.user, design)
                if not allowed:
                    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                        return JsonResponse({
                            'error': data.get('message', 'Download limit reached.'),
                            'upgrade_reason': reason,
                            'upgrade_data': data,
                        }, status=403)
                    messages.warning(request, data.get('message', 'Download limit reached.'))
                    if reason == 'premium_required':
                        return redirect('core:pricing')
                    return redirect('subscription:plans')
        return view_func(request, *args, **kwargs)
    return wrapper


def check_ai_generation_limit(view_func):
    """Decorator: check AI generation limit before allowing generation."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Please login to use AI Generator.'}, status=401)

        allowed, reason, data = can_use_ai_generation(request.user)
        if not allowed:
            return JsonResponse({
                'error': data.get('message', 'AI generation limit reached.'),
                'upgrade_reason': reason,
                'upgrade_data': data,
                'upgrade_url': '/subscription/plans/',
            }, status=403)
        return view_func(request, *args, **kwargs)
    return wrapper


def plan_required(min_plan_slug=None, feature=None):
    """Decorator: ensure user has at least the specified plan or feature."""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('accounts:login')

            plan = get_effective_plan(request.user)
            if not plan:
                messages.warning(request, 'Subscription required.')
                return redirect('subscription:plans')

            if min_plan_slug:
                from .models import Plan
                try:
                    min_plan = Plan.objects.get(slug=min_plan_slug, is_active=True)
                    if plan.sort_order < min_plan.sort_order:
                        messages.warning(request, f'This feature requires the {min_plan.name} plan or higher.')
                        return redirect('subscription:plans')
                except Plan.DoesNotExist:
                    pass

            if feature and not getattr(plan, feature, False):
                messages.warning(request, f'Your plan does not include this feature.')
                return redirect('subscription:plans')

            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
