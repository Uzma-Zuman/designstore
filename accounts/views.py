from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.conf import settings
from django.utils import timezone
from .forms import LoginForm, RegisterForm, ProfileUpdateForm, CustomPasswordChangeForm
from .models import Profile, Notification
from .decorators import premium_required
from .utils import send_verification_email, send_password_reset_email


# ================= LOGIN =================

def login_view(request):
    if request.user.is_authenticated:
        return redirect(settings.LOGIN_REDIRECT_URL)

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            remember_me = form.cleaned_data['remember_me']

            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)
                if not remember_me:
                    request.session.set_expiry(0)

                next_url = request.GET.get('next')
                if next_url:
                    return redirect(next_url)

                messages.success(request, f'Welcome back, {user.username}!')
                return redirect(settings.LOGIN_REDIRECT_URL)
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()

    return render(request, 'auth/login.html', {'form': form})


# ================= REGISTER =================

def register_view(request):
    if request.user.is_authenticated:
        return redirect(settings.LOGIN_REDIRECT_URL)

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)

            try:
                send_verification_email(request, user)
                messages.success(request, 'Account created! Check your email to verify your address.')
            except Exception:
                messages.success(request, 'Account created! You can verify your email later.')

            return redirect(settings.LOGIN_REDIRECT_URL)
    else:
        form = RegisterForm()

    return render(request, 'auth/register.html', {'form': form})


# ================= LOGOUT =================

def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect(settings.LOGOUT_REDIRECT_URL)


# ================= EMAIL VERIFICATION =================

def verify_email(request, user_id, token):
    user = get_object_or_404(User, id=user_id)
    stored_token = request.session.get(f'verify_token_{user.id}')

    if stored_token and stored_token == token:
        profile, _ = Profile.objects.get_or_create(user=user)
        profile.email_verified = True
        profile.save()
        del request.session[f'verify_token_{user.id}']
        messages.success(request, 'Email verified successfully!')
    else:
        messages.error(request, 'Invalid or expired verification link.')

    return redirect(settings.LOGIN_REDIRECT_URL)


# ================= PASSWORD RESET =================

def password_reset(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = User.objects.get(email=email)
            send_password_reset_email(request, user)
            messages.success(request, 'Check your email for password reset instructions.')
            return redirect('accounts:password_reset_done')
        except User.DoesNotExist:
            messages.error(request, 'No account found with this email address.')

    return render(request, 'auth/password_reset.html')


def password_reset_done(request):
    return render(request, 'auth/password_reset_done.html')


def password_reset_confirm(request, user_id, token):
    user = get_object_or_404(User, id=user_id)
    stored_token = request.session.get(f'reset_token_{user.id}')

    if not stored_token or stored_token != token:
        messages.error(request, 'Invalid or expired reset link.')
        return redirect('accounts:login')

    if request.method == 'POST':
        password = request.POST.get('password')
        confirm = request.POST.get('confirm_password')

        if password and confirm and password == confirm and len(password) >= 8:
            user.set_password(password)
            user.save()
            del request.session[f'reset_token_{user.id}']
            messages.success(request, 'Password reset successfully! Please log in.')
            return redirect('accounts:login')
        else:
            messages.error(request, 'Passwords must match and be at least 8 characters.')

    return render(request, 'auth/password_reset_confirm.html', {'user_id': user_id, 'token': token})


def password_reset_complete(request):
    return render(request, 'auth/password_reset_complete.html')


# ================= PROFILE =================

@login_required
def profile_update(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('accounts:dashboard')
    else:
        form = ProfileUpdateForm(instance=profile)

    return render(request, 'auth/profile_edit.html', {'form': form, 'profile': profile})


# ================= PASSWORD CHANGE =================

@login_required
def password_change(request):
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Password changed successfully.')
            return redirect('accounts:dashboard')
    else:
        form = CustomPasswordChangeForm(request.user)

    return render(request, 'auth/password_change.html', {'form': form})


# ================= NOTIFICATIONS =================

@login_required
def notification_list(request):
    notifications = Notification.objects.filter(user=request.user)[:20]
    return render(request, 'accounts/notification_list.html', {'notifications': notifications})


@login_required
def notification_data(request):
    notifs = Notification.objects.filter(user=request.user)[:5]
    data = []
    for n in notifs:
        data.append({
            'id': n.id,
            'type': n.type,
            'message': n.message,
            'link': n.link,
            'is_read': n.is_read,
            'created_at': n.created_at.isoformat(),
            'time_ago': '',
        })
    return JsonResponse({'notifications': data})


@login_required
@require_POST
@csrf_exempt
def mark_notification_read(request, notif_id):
    if notif_id == 0:
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return JsonResponse({'status': 'ok'})
    Notification.objects.filter(id=notif_id, user=request.user).update(is_read=True)
    return JsonResponse({'status': 'ok'})


# ================= NOTIFICATION PREFERENCES =================

@login_required
def save_notification_prefs(request):
    if request.method == 'POST':
        profile, _ = Profile.objects.get_or_create(user=request.user)
        prefs = {}
        for key in ['new_releases', 'weekly_newsletter', 'order_updates']:
            prefs[key] = key in request.POST
        profile.notification_prefs = prefs
        profile.save(update_fields=['notification_prefs'])
        messages.success(request, 'Notification preferences saved.')
    return redirect('accounts:dashboard')


# ================= DASHBOARD =================

@login_required
def dashboard(request):
    from designs.models import Download, Wishlist, Design
    from checkout.models import Order
    from ai_generator.models import AIDesign

    profile, _ = Profile.objects.get_or_create(user=request.user)

    recent_downloads = Download.objects.filter(user=request.user).select_related('design')[:5]
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('design')[:5]
    orders = Order.objects.filter(user=request.user).order_by('-created_at')[:5]
    notifications = Notification.objects.filter(user=request.user)[:5]

    ai_designs = AIDesign.objects.filter(user=request.user)
    ai_designs_count = ai_designs.count()
    ai_recent_designs = ai_designs.order_by('-created_at')[:3]

    context = {
        'downloads_count': Download.objects.filter(user=request.user).count(),
        'wishlist_count': Wishlist.objects.filter(user=request.user).count(),
        'orders_count': Order.objects.filter(user=request.user).count(),
        'plan': 'Premium' if profile.is_premium else 'Free',
        'recent_downloads': recent_downloads,
        'wishlist_items': wishlist_items,
        'orders': orders,
        'notifications': notifications,
        'profile': profile,
        'ai_designs_count': ai_designs_count,
        'ai_recent_designs': ai_recent_designs,
    }

    return render(request, 'dashboard/dashboard.html', context)


# ================= SUBSCRIPTION MANAGEMENT =================

@login_required
def subscription_plans(request):
    from checkout.models import SubscriptionPlan, Subscription
    plans = SubscriptionPlan.objects.filter(is_active=True)
    user_sub = Subscription.objects.filter(user=request.user).last()
    if user_sub:
        user_sub.expire_if_needed()
    context = {
        'plans': plans,
        'subscription': user_sub,
        'active_section': 'subscription',
    }
    return render(request, 'accounts/subscription_plans.html', context)


@login_required
def subscription_create(request, plan_id):
    from checkout.models import SubscriptionPlan, Subscription
    plan = get_object_or_404(SubscriptionPlan, id=plan_id, is_active=True)
    existing = Subscription.objects.filter(user=request.user, status='active').last()
    if existing:
        messages.info(request, 'You already have an active subscription.')
        return redirect('accounts:subscription_plans')

    if request.method == 'POST':
        import uuid
        sub = Subscription.objects.create(
            user=request.user,
            plan=plan,
            status='active',
            start_date=timezone.now(),
            end_date=timezone.now() + timedelta(days=plan.duration_days),
            auto_renew=request.POST.get('auto_renew') == 'on',
        )
        profile, _ = Profile.objects.get_or_create(user=request.user)
        profile.is_premium = True
        profile.save(update_fields=['is_premium'])
        messages.success(request, f'Subscribed to {plan.name}! Welcome to Premium.')
        return redirect('accounts:dashboard')

    context = {'plan': plan, 'active_section': 'subscription'}
    return render(request, 'accounts/subscription_confirm.html', context)


@login_required
def subscription_cancel(request):
    from checkout.models import Subscription
    sub = Subscription.objects.filter(user=request.user, status='active').last()
    if sub:
        sub.status = 'cancelled'
        sub.cancelled_at = timezone.now()
        sub.save(update_fields=['status', 'cancelled_at'])
        messages.success(request, 'Subscription cancelled. Premium access ends on your current expiry date.')
    else:
        messages.error(request, 'No active subscription found.')
    return redirect('accounts:dashboard')


# ================= ACCESS DENIED =================

def access_denied(request):
    return render(request, 'admin/access_denied.html')


@login_required
def subscription_history(request):
    from checkout.models import Subscription
    subs = Subscription.objects.filter(user=request.user).select_related('plan').order_by('-created_at')
    context = {
        'subscriptions': subs,
        'active_section': 'subscription',
    }
    return render(request, 'accounts/subscription_history.html', context)
