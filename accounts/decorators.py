from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps


def premium_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, 'Please log in to access this feature.')
            return redirect('accounts:login')

        profile = getattr(request.user, 'profile', None)
        if not profile or not profile.is_premium:
            messages.warning(request, 'This feature requires a premium membership.')
            return redirect('core:pricing')

        return view_func(request, *args, **kwargs)

    return _wrapped_view


def subscription_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, 'Please log in to access this feature.')
            return redirect('accounts:login')

        from checkout.models import Subscription
        profile = getattr(request.user, 'profile', None)
        active_sub = Subscription.objects.filter(user=request.user, status='active').last()
        if active_sub:
            active_sub.expire_if_needed()
            if active_sub.status != 'active':
                active_sub = None

        premium_ok = profile and profile.is_premium
        sub_ok = active_sub is not None

        if not premium_ok and not sub_ok:
            messages.warning(request, 'An active subscription is required to access this feature.')
            return redirect('accounts:subscription_plans')

        return view_func(request, *args, **kwargs)

    return _wrapped_view
