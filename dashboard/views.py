from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_not_required
from django.contrib import messages
from django.db.models import Count, Sum, Avg, Q
from django.urls import reverse
from django.http import JsonResponse, HttpResponse
from django.conf import settings
from designs.models import Design, Category, SubCategory, Tag, Review, Download, DesignGallery, Wishlist
from checkout.models import Order, OrderItem, Coupon, Payment, Invoice
from blog.models import Blog, BlogCategory, Comment
from custom_orders.models import CustomOrder
from core.models import Contact, Newsletter, PremiumPlan, UserMembership
from accounts.models import Profile, Notification, UserActivity
from .models import (
    SiteSetting, NavigationLink, HomepageSection, FooterLink,
    Testimonial, FAQ, SystemLog, AdminNotification, Backup,
    MediaFolder, MediaFile, Permission, Role, UserRole
)
from .forms import (
    DesignForm, CategoryForm, SubCategoryForm, TagForm, ReviewForm,
    UserForm, ProfileForm, OrderForm, CouponForm,
    BlogForm, BlogCategoryForm, CommentForm, CustomOrderForm,
    SiteSettingForm, NavigationLinkForm, HomepageSectionForm, FooterLinkForm,
    TestimonialForm, FAQForm, AdminNotificationForm, BackupForm,
    MediaFolderForm, PermissionForm, RoleForm,
    ContactForm, PremiumPlanForm, NewsletterForm,
)
from datetime import datetime, timedelta
from django.utils import timezone
import json
import os
import shutil
import zipfile
import tarfile

# ===================== HELPERS =====================

def get_stats():
    users_total = User.objects.count()
    active_today = UserActivity.objects.filter(created_at__date=datetime.now().date()).values('user').distinct().count()
    designs_total = Design.objects.count()
    free_count = Design.objects.filter(type='free').count()
    premium_count = Design.objects.filter(type='premium').count()
    orders_total = Order.objects.count()
    orders_pending = Order.objects.filter(status='pending').count()
    orders_completed = Order.objects.filter(status='completed').count()
    revenue_total = Order.objects.aggregate(t=Sum('total'))['t'] or 0
    reviews_total = Review.objects.count()
    reviews_pending = Review.objects.filter(is_approved=False).count()
    blog_total = Blog.objects.count()
    blog_published = Blog.objects.filter(is_published=True).count()
    contacts_unread = Contact.objects.filter(is_read=False).count()
    custom_orders_pending = CustomOrder.objects.filter(status='pending').count()
    subscribers = Newsletter.objects.filter(is_active=True).count()
    downloads_total = Download.objects.count()
    categories_total = Category.objects.count()
    storage_used = 0
    media_root = settings.MEDIA_ROOT
    if os.path.exists(media_root):
        for dirpath, dirnames, filenames in os.walk(media_root):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                try:
                    storage_used += os.path.getsize(fp)
                except OSError:
                    pass
    return {
        'users_total': users_total,
        'active_today': active_today,
        'designs_total': designs_total,
        'free_count': free_count,
        'premium_count': premium_count,
        'orders_total': orders_total,
        'orders_pending': orders_pending,
        'orders_completed': orders_completed,
        'revenue_total': revenue_total,
        'reviews_total': reviews_total,
        'reviews_pending': reviews_pending,
        'blog_total': blog_total,
        'blog_published': blog_published,
        'contacts_unread': contacts_unread,
        'custom_orders_pending': custom_orders_pending,
        'subscribers': subscribers,
        'downloads_total': downloads_total,
        'categories_total': categories_total,
        'storage_used': storage_used,
    }


def log_action(user, action, model_name, object_id=None, description='', ip=''):
    SystemLog.objects.create(
        user=user, action=action, model_name=model_name,
        object_id=object_id, description=description, ip_address=ip
    )


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')


# ===================== DASHBOARD =====================

@staff_member_required
def admin_dashboard(request):
    stats = get_stats()
    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:10]
    recent_reviews = Review.objects.select_related('user', 'design').order_by('-created_at')[:5]
    pending_custom_orders = CustomOrder.objects.filter(status__in=['pending', 'review']).order_by('-created_at')[:5]
    recent_users = User.objects.order_by('-date_joined')[:10]
    top_designs = Design.objects.order_by('-downloads')[:5]
    recent_activity = SystemLog.objects.select_related('user').order_by('-created_at')[:15]
    latest_uploads = Design.objects.exclude(preview_image='').exclude(preview_image__isnull=True).order_by('-created_at')[:8]
    premium_users = User.objects.filter(profile__is_premium=True).count()
    new_users_today = User.objects.filter(date_joined__date=timezone.now().date()).count()

    orders_chart = []
    now = timezone.now()
    for i in range(6, -1, -1):
        day = now - timedelta(days=i)
        count = Order.objects.filter(created_at__date=day.date()).count()
        orders_chart.append({'day': day.strftime('%a'), 'count': count})

    monthly_revenue = []
    for i in range(5, -1, -1):
        month = now.month - i
        year = now.year
        while month < 1:
            month += 12
            year -= 1
        while month > 12:
            month -= 12
            year += 1
        total = Order.objects.filter(
            created_at__month=month, created_at__year=year, status='completed'
        ).aggregate(t=Sum('total'))['t'] or 0
        monthly_revenue.append({
            'month': datetime(year, month, 1).strftime('%b'),
            'total': float(total),
        })

    context = {
        'stats': stats,
        'recent_orders': recent_orders,
        'recent_reviews': recent_reviews,
        'pending_custom_orders': pending_custom_orders,
        'recent_users': recent_users,
        'top_designs': top_designs,
        'recent_activity': recent_activity,
        'latest_uploads': latest_uploads,
        'premium_users': premium_users,
        'new_users_today': new_users_today,
        'monthly_revenue': monthly_revenue,
        'orders_chart': json.dumps(orders_chart),
        'active_section': 'dashboard',
    }
    return render(request, 'admin/index.html', context)


# ===================== DESIGNS =====================

@staff_member_required
def design_list(request):
    designs = Design.objects.select_related('category').all().order_by('-created_at')
    query = request.GET.get('q')
    cat = request.GET.get('category')
    design_type = request.GET.get('type')
    status_filter = request.GET.get('status')
    if query:
        designs = designs.filter(Q(title__icontains=query) | Q(description__icontains=query) | Q(tags__name__icontains=query))
    if cat:
        designs = designs.filter(category_id=cat)
    if design_type:
        designs = designs.filter(type=design_type)
    if status_filter:
        designs = designs.filter(status=status_filter)
    categories = Category.objects.all()
    context = {
        'designs': designs,
        'categories': categories,
        'active_section': 'designs',
    }
    return render(request, 'admin/design_list.html', context)


@staff_member_required
def design_create(request):
    if request.method == 'POST':
        form = DesignForm(request.POST, request.FILES)
        if form.is_valid():
            design = form.save()
            log_action(request.user, 'create', 'Design', design.id, f'Created design: {design.title}', get_client_ip(request))
            messages.success(request, 'Design created successfully')
            return redirect('dashboard:design_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = DesignForm()
    context = {
        'form': form,
        'categories': Category.objects.all(),
        'is_create': True,
        'active_section': 'designs',
    }
    return render(request, 'admin/design_form.html', context)


@staff_member_required
def design_edit(request, pk):
    design = get_object_or_404(Design, pk=pk)
    if request.method == 'POST':
        form = DesignForm(request.POST, request.FILES, instance=design)
        if form.is_valid():
            form.save()
            log_action(request.user, 'update', 'Design', design.id, f'Updated design: {design.title}', get_client_ip(request))
            messages.success(request, 'Design updated successfully')
            return redirect('dashboard:design_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = DesignForm(instance=design)
    context = {
        'form': form,
        'design': design,
        'categories': Category.objects.all(),
        'is_create': False,
        'active_section': 'designs',
    }
    return render(request, 'admin/design_form.html', context)


@staff_member_required
def design_delete(request, pk):
    design = get_object_or_404(Design, pk=pk)
    if request.method == 'POST':
        title = design.title
        design.delete()
        log_action(request.user, 'delete', 'Design', pk, f'Deleted design: {title}', get_client_ip(request))
        messages.success(request, 'Design deleted successfully')
        return redirect('dashboard:design_list')
    context = {
        'object': design,
        'title': f'Delete "{design.title}"',
        'active_section': 'designs',
    }
    return render(request, 'admin/confirm_delete.html', context)


@staff_member_required
def design_duplicate(request, pk):
    original = get_object_or_404(Design, pk=pk)
    original.pk = None
    original.slug = f'{original.slug}-copy-{int(datetime.now().timestamp())}'
    original.title = f'{original.title} (Copy)'
    original.save()
    log_action(request.user, 'create', 'Design', original.id, f'Duplicated design from #{pk}', get_client_ip(request))
    messages.success(request, 'Design duplicated successfully')
    return redirect('dashboard:design_edit', pk=original.id)


@staff_member_required
def design_toggle_flag(request, pk, flag):
    design = get_object_or_404(Design, pk=pk)
    flags = {
        'featured': 'is_featured',
        'trending': 'is_trending',
        'premium': 'is_premium',
        'popular': 'is_popular',
        'active': 'is_active',
        'homepage': 'show_on_homepage',
        'sale': 'is_on_sale',
        'badge_featured': 'badge_featured',
        'badge_trending': 'badge_trending',
        'badge_new': 'badge_new',
        'badge_sale': 'badge_sale',
        'badge_premium': 'badge_premium',
    }
    if flag in flags:
        setattr(design, flags[flag], not getattr(design, flags[flag]))
        design.save()
        log_action(request.user, 'update', 'Design', design.id, f'Toggled {flag} on design: {design.title}', get_client_ip(request))
        messages.success(request, f'Design {flag} toggled')
    return redirect('dashboard:design_list')


@staff_member_required
def design_archive(request, pk):
    design = get_object_or_404(Design, pk=pk)
    design.status = 'archived'
    design.save()
    messages.success(request, 'Design archived')
    return redirect('dashboard:design_list')


@staff_member_required
def design_restore(request, pk):
    design = get_object_or_404(Design, pk=pk)
    design.status = 'published'
    design.save()
    messages.success(request, 'Design restored')
    return redirect('dashboard:design_list')


@staff_member_required
def design_bulk_action(request):
    if request.method == 'POST':
        action = request.POST.get('bulk_action')
        ids = request.POST.getlist('design_ids')
        if ids and action:
            if action == 'delete':
                Design.objects.filter(id__in=ids).delete()
                messages.success(request, f'{len(ids)} designs deleted')
            elif action == 'publish':
                Design.objects.filter(id__in=ids).update(status='published')
                messages.success(request, f'{len(ids)} designs published')
            elif action == 'draft':
                Design.objects.filter(id__in=ids).update(status='draft')
                messages.success(request, f'{len(ids)} designs set to draft')
            elif action == 'archive':
                Design.objects.filter(id__in=ids).update(status='archived')
                messages.success(request, f'{len(ids)} designs archived')
            elif action == 'feature':
                Design.objects.filter(id__in=ids).update(is_featured=True)
                messages.success(request, f'{len(ids)} designs featured')
            elif action == 'unfeature':
                Design.objects.filter(id__in=ids).update(is_featured=False)
                messages.success(request, f'{len(ids)} designs unfeatured')
            elif action == 'premium':
                Design.objects.filter(id__in=ids).update(type='premium')
                messages.success(request, f'{len(ids)} designs set to premium')
            elif action == 'free':
                Design.objects.filter(id__in=ids).update(type='free')
                messages.success(request, f'{len(ids)} designs set to free')
    return redirect('dashboard:design_list')


# ===================== CATEGORIES =====================

@staff_member_required
def category_list(request):
    categories = Category.objects.annotate(design_count=Count('designs')).order_by('display_order', 'name')
    context = {
        'categories': categories,
        'active_section': 'categories',
    }
    return render(request, 'admin/category_list.html', context)


@staff_member_required
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            log_action(request.user, 'create', 'Category', form.instance.id, f'Created category: {form.instance.name}', get_client_ip(request))
            messages.success(request, 'Category created successfully')
            return redirect('dashboard:category_list')
    else:
        form = CategoryForm()
    context = {
        'form': form,
        'is_create': True,
        'active_section': 'categories',
    }
    return render(request, 'admin/category_form.html', context)


@staff_member_required
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            log_action(request.user, 'update', 'Category', pk, f'Updated category: {category.name}', get_client_ip(request))
            messages.success(request, 'Category updated successfully')
            return redirect('dashboard:category_list')
    else:
        form = CategoryForm(instance=category)
    context = {
        'form': form,
        'category': category,
        'is_create': False,
        'active_section': 'categories',
    }
    return render(request, 'admin/category_form.html', context)


@staff_member_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        name = category.name
        category.delete()
        log_action(request.user, 'delete', 'Category', pk, f'Deleted category: {name}', get_client_ip(request))
        messages.success(request, 'Category deleted successfully')
        return redirect('dashboard:category_list')
    context = {
        'object': category,
        'title': f'Delete "{category.name}"',
        'active_section': 'categories',
    }
    return render(request, 'admin/confirm_delete.html', context)


@staff_member_required
def category_toggle(request, pk):
    category = get_object_or_404(Category, pk=pk)
    category.is_active = not category.is_active
    category.save()
    messages.success(request, f'Category {"activated" if category.is_active else "deactivated"}')
    return redirect('dashboard:category_list')


# ===================== SUB CATEGORIES =====================

@staff_member_required
def subcategory_list(request):
    subcategories = SubCategory.objects.select_related('category').annotate(design_count=Count('designs')).order_by('name')
    context = {
        'subcategories': subcategories,
        'active_section': 'subcategories',
    }
    return render(request, 'admin/subcategory_list.html', context)


@staff_member_required
def subcategory_create(request):
    if request.method == 'POST':
        form = SubCategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Subcategory created successfully')
            return redirect('dashboard:subcategory_list')
    else:
        form = SubCategoryForm()
    context = {
        'form': form,
        'is_create': True,
        'active_section': 'subcategories',
    }
    return render(request, 'admin/subcategory_form.html', context)


@staff_member_required
def subcategory_edit(request, pk):
    sub = get_object_or_404(SubCategory, pk=pk)
    if request.method == 'POST':
        form = SubCategoryForm(request.POST, request.FILES, instance=sub)
        if form.is_valid():
            form.save()
            messages.success(request, 'Subcategory updated')
            return redirect('dashboard:subcategory_list')
    else:
        form = SubCategoryForm(instance=sub)
    context = {
        'form': form,
        'subcategory': sub,
        'is_create': False,
        'active_section': 'subcategories',
    }
    return render(request, 'admin/subcategory_form.html', context)


@staff_member_required
def subcategory_delete(request, pk):
    sub = get_object_or_404(SubCategory, pk=pk)
    if request.method == 'POST':
        sub.delete()
        messages.success(request, 'Subcategory deleted')
        return redirect('dashboard:subcategory_list')
    context = {
        'object': sub,
        'title': f'Delete "{sub.name}"',
        'active_section': 'subcategories',
    }
    return render(request, 'admin/confirm_delete.html', context)


# ===================== USERS =====================

@staff_member_required
def user_list(request):
    users = User.objects.select_related('profile').all().order_by('-date_joined')
    query = request.GET.get('q')
    role = request.GET.get('role')
    status = request.GET.get('status')
    if query:
        users = users.filter(Q(username__icontains=query) | Q(email__icontains=query) | Q(first_name__icontains=query) | Q(last_name__icontains=query))
    if role == 'admin':
        users = users.filter(is_staff=True)
    elif role == 'user':
        users = users.filter(is_staff=False)
    elif role == 'premium':
        users = users.filter(profile__is_premium=True)
    if status == 'active':
        users = users.filter(is_active=True)
    elif status == 'inactive':
        users = users.filter(is_active=False)
    context = {
        'users': users,
        'active_section': 'users',
    }
    return render(request, 'admin/user_list.html', context)


@staff_member_required
def user_edit(request, pk):
    user = get_object_or_404(User.objects.select_related('profile'), pk=pk)
    if request.method == 'POST':
        form = UserForm(request.POST, instance=user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=getattr(user, 'profile', None))
        if form.is_valid() and profile_form.is_valid():
            form.save()
            profile_form.save()
            log_action(request.user, 'update', 'User', pk, f'Updated user: {user.username}', get_client_ip(request))
            messages.success(request, 'User updated successfully')
            return redirect('dashboard:user_list')
    else:
        form = UserForm(instance=user)
        profile_form = ProfileForm(instance=getattr(user, 'profile', None))
    context = {
        'form': form,
        'profile_form': profile_form,
        'edit_user': user,
        'active_section': 'users',
    }
    return render(request, 'admin/user_form.html', context)


@staff_member_required
def user_toggle_active(request, pk):
    user = get_object_or_404(User, pk=pk)
    user.is_active = not user.is_active
    user.save()
    status = 'activated' if user.is_active else 'suspended'
    log_action(request.user, 'update', 'User', pk, f'{status} user: {user.username}', get_client_ip(request))
    messages.success(request, f'User {status} successfully')
    return redirect('dashboard:user_list')


@staff_member_required
def user_delete(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        username = user.username
        user.delete()
        log_action(request.user, 'delete', 'User', pk, f'Deleted user: {username}', get_client_ip(request))
        messages.success(request, 'User deleted successfully')
        return redirect('dashboard:user_list')
    context = {
        'object': user,
        'title': f'Delete user "{user.username}"',
        'active_section': 'users',
    }
    return render(request, 'admin/confirm_delete.html', context)


@staff_member_required
def user_view_detail(request, pk):
    user = get_object_or_404(User.objects.select_related('profile'), pk=pk)
    downloads = Download.objects.filter(user=user).select_related('design')[:20]
    orders = Order.objects.filter(user=user).order_by('-created_at')[:10]
    wishlist = Wishlist.objects.filter(user=user).select_related('design')[:20]
    reviews = Review.objects.filter(user=user).select_related('design')[:10]
    notifications = Notification.objects.filter(user=user).order_by('-created_at')[:20]
    context = {
        'view_user': user,
        'downloads': downloads,
        'orders': orders,
        'wishlist': wishlist,
        'reviews': reviews,
        'notifications': notifications,
        'active_section': 'users',
    }
    return render(request, 'admin/user_detail.html', context)


@staff_member_required
def user_reset_password(request, pk):
    user = get_object_or_404(User, pk=pk)
    from django.contrib.auth.forms import SetPasswordForm
    if request.method == 'POST':
        form = SetPasswordForm(user, request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f'Password reset for {user.username}')
            return redirect('dashboard:user_list')
    else:
        form = SetPasswordForm(user)
    context = {
        'form': form,
        'edit_user': user,
        'active_section': 'users',
    }
    return render(request, 'admin/user_reset_password.html', context)


# ===================== ORDERS =====================

@staff_member_required
def order_list(request):
    orders = Order.objects.select_related('user').prefetch_related('items__design').all().order_by('-created_at')
    status_filter = request.GET.get('status')
    query = request.GET.get('q')
    if status_filter:
        orders = orders.filter(status=status_filter)
    if query:
        orders = orders.filter(Q(id__icontains=query) | Q(user__username__icontains=query) | Q(billing_email__icontains=query))
    context = {
        'orders': orders,
        'active_section': 'orders',
        'status_counts': {
            'all': Order.objects.count(),
            'pending': Order.objects.filter(status='pending').count(),
            'processing': Order.objects.filter(status='processing').count(),
            'completed': Order.objects.filter(status='completed').count(),
            'cancelled': Order.objects.filter(status='cancelled').count(),
            'refunded': Order.objects.filter(status='refunded').count(),
        },
    }
    return render(request, 'admin/order_list.html', context)


@staff_member_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.select_related('user', 'coupon').prefetch_related('items__design', 'payments', 'invoices'),
        pk=pk
    )
    context = {
        'order': order,
        'active_section': 'orders',
    }
    return render(request, 'admin/order_detail.html', context)


@staff_member_required
def order_update_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            log_action(request.user, 'update', 'Order', pk, f'Order #{order.id} status -> {new_status}', get_client_ip(request))
            messages.success(request, f'Order #{order.id} status updated to {new_status}')
        else:
            messages.error(request, 'Invalid status')
    return redirect('dashboard:order_detail', pk=pk)


@staff_member_required
def order_delete(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        order.delete()
        messages.success(request, 'Order deleted')
        return redirect('dashboard:order_list')
    context = {
        'object': order,
        'title': f'Delete Order #{order.id}',
        'active_section': 'orders',
    }
    return render(request, 'admin/confirm_delete.html', context)


# ===================== PAYMENTS =====================

@staff_member_required
def payment_list(request):
    payments = Payment.objects.select_related('order__user').all().order_by('-created_at')
    context = {
        'payments': payments,
        'active_section': 'payments',
    }
    return render(request, 'admin/payment_list.html', context)


@staff_member_required
def transaction_list(request):
    transactions = Payment.objects.all().order_by('-created_at')
    context = {
        'transactions': transactions,
        'active_section': 'payments',
    }
    return render(request, 'admin/transaction_list.html', context)


# ===================== REVIEWS =====================

@staff_member_required
def review_list(request):
    reviews = Review.objects.select_related('user', 'design').all().order_by('-created_at')
    status = request.GET.get('status')
    if status == 'approved':
        reviews = reviews.filter(is_approved=True)
    elif status == 'pending':
        reviews = reviews.filter(is_approved=False)
    context = {
        'reviews': reviews,
        'active_section': 'reviews',
    }
    return render(request, 'admin/review_list.html', context)


@staff_member_required
def review_approve(request, pk):
    review = get_object_or_404(Review, pk=pk)
    review.is_approved = not review.is_approved
    review.save()
    log_action(request.user, 'update', 'Review', pk, f'Review {"approved" if review.is_approved else "unapproved"}', get_client_ip(request))
    messages.success(request, f'Review {"approved" if review.is_approved else "unapproved"}')
    return redirect('dashboard:review_list')


@staff_member_required
def review_delete(request, pk):
    review = get_object_or_404(Review, pk=pk)
    if request.method == 'POST':
        review.delete()
        messages.success(request, 'Review deleted')
        return redirect('dashboard:review_list')
    context = {
        'object': review,
        'title': 'Delete review',
        'active_section': 'reviews',
    }
    return render(request, 'admin/confirm_delete.html', context)


@staff_member_required
def review_edit(request, pk):
    review = get_object_or_404(Review, pk=pk)
    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, 'Review updated')
            return redirect('dashboard:review_list')
    else:
        form = ReviewForm(instance=review)
    context = {
        'form': form,
        'review': review,
        'active_section': 'reviews',
    }
    return render(request, 'admin/review_form.html', context)


@staff_member_required
def review_toggle_pin(request, pk):
    review = get_object_or_404(Review, pk=pk)
    review.is_pinned = not review.is_pinned
    review.save()
    messages.success(request, f'Review {"pinned" if review.is_pinned else "unpinned"}')
    return redirect('dashboard:review_list')


@staff_member_required
def review_toggle_feature(request, pk):
    review = get_object_or_404(Review, pk=pk)
    review.is_featured = not review.is_featured
    review.save()
    messages.success(request, f'Review {"featured" if review.is_featured else "unfeatured"}')
    return redirect('dashboard:review_list')


# ===================== BLOG =====================

@staff_member_required
def blog_list(request):
    blogs = Blog.objects.select_related('author', 'category').all().order_by('-created_at')
    query = request.GET.get('q')
    cat = request.GET.get('category')
    status_filter = request.GET.get('status')
    if query:
        blogs = blogs.filter(Q(title__icontains=query) | Q(content__icontains=query))
    if cat:
        blogs = blogs.filter(category_id=cat)
    if status_filter == 'published':
        blogs = blogs.filter(is_published=True)
    elif status_filter == 'draft':
        blogs = blogs.filter(is_published=False)
    context = {
        'blogs': blogs,
        'categories': BlogCategory.objects.all(),
        'active_section': 'blog',
    }
    return render(request, 'admin/blog_list.html', context)


@staff_member_required
def blog_create(request):
    if request.method == 'POST':
        form = BlogForm(request.POST, request.FILES)
        if form.is_valid():
            blog = form.save(commit=False)
            blog.author = request.user
            blog.save()
            form.save_m2m()
            log_action(request.user, 'create', 'Blog', blog.id, f'Created blog: {blog.title}', get_client_ip(request))
            messages.success(request, 'Blog post created successfully')
            return redirect('dashboard:blog_list')
    else:
        form = BlogForm()
    context = {
        'form': form,
        'is_create': True,
        'active_section': 'blog',
    }
    return render(request, 'admin/blog_form.html', context)


@staff_member_required
def blog_edit(request, pk):
    blog = get_object_or_404(Blog, pk=pk)
    if request.method == 'POST':
        form = BlogForm(request.POST, request.FILES, instance=blog)
        if form.is_valid():
            form.save()
            log_action(request.user, 'update', 'Blog', pk, f'Updated blog: {blog.title}', get_client_ip(request))
            messages.success(request, 'Blog post updated successfully')
            return redirect('dashboard:blog_list')
    else:
        form = BlogForm(instance=blog)
    context = {
        'form': form,
        'blog': blog,
        'is_create': False,
        'active_section': 'blog',
    }
    return render(request, 'admin/blog_form.html', context)


@staff_member_required
def blog_delete(request, pk):
    blog = get_object_or_404(Blog, pk=pk)
    if request.method == 'POST':
        blog.delete()
        messages.success(request, 'Blog post deleted')
        return redirect('dashboard:blog_list')
    context = {
        'object': blog,
        'title': f'Delete "{blog.title}"',
        'active_section': 'blog',
    }
    return render(request, 'admin/confirm_delete.html', context)


@staff_member_required
def blog_toggle_publish(request, pk):
    blog = get_object_or_404(Blog, pk=pk)
    blog.is_published = not blog.is_published
    if blog.is_published and not blog.published_at:
        blog.published_at = timezone.now()
    blog.save()
    messages.success(request, f'Blog {"published" if blog.is_published else "unpublished"}')
    return redirect('dashboard:blog_list')


# ===================== BLOG CATEGORIES =====================

@staff_member_required
def blog_category_list(request):
    categories = BlogCategory.objects.annotate(post_count=Count('blogs')).order_by('name')
    context = {
        'categories': categories,
        'active_section': 'blog_categories',
    }
    return render(request, 'admin/blog_category_list.html', context)


@staff_member_required
def blog_category_create(request):
    if request.method == 'POST':
        form = BlogCategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Blog category created')
            return redirect('dashboard:blog_category_list')
    else:
        form = BlogCategoryForm()
    context = {
        'form': form,
        'is_create': True,
        'active_section': 'blog_categories',
    }
    return render(request, 'admin/blog_category_form.html', context)


@staff_member_required
def blog_category_edit(request, pk):
    cat = get_object_or_404(BlogCategory, pk=pk)
    if request.method == 'POST':
        form = BlogCategoryForm(request.POST, instance=cat)
        if form.is_valid():
            form.save()
            messages.success(request, 'Blog category updated')
            return redirect('dashboard:blog_category_list')
    else:
        form = BlogCategoryForm(instance=cat)
    context = {
        'form': form,
        'category': cat,
        'is_create': False,
        'active_section': 'blog_categories',
    }
    return render(request, 'admin/blog_category_form.html', context)


@staff_member_required
def blog_category_delete(request, pk):
    cat = get_object_or_404(BlogCategory, pk=pk)
    if request.method == 'POST':
        cat.delete()
        messages.success(request, 'Blog category deleted')
        return redirect('dashboard:blog_category_list')
    context = {
        'object': cat,
        'title': f'Delete "{cat.name}"',
        'active_section': 'blog_categories',
    }
    return render(request, 'admin/confirm_delete.html', context)


# ===================== COMMENTS =====================

@staff_member_required
def comment_list(request):
    comments = Comment.objects.select_related('user', 'blog').all().order_by('-created_at')
    status = request.GET.get('status')
    if status == 'approved':
        comments = comments.filter(is_approved=True)
    elif status == 'pending':
        comments = comments.filter(is_approved=False)
    context = {
        'comments': comments,
        'active_section': 'blog',
    }
    return render(request, 'admin/comment_list.html', context)


@staff_member_required
def comment_approve(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    comment.is_approved = not comment.is_approved
    comment.save()
    messages.success(request, f'Comment {"approved" if comment.is_approved else "unapproved"}')
    return redirect('dashboard:comment_list')


@staff_member_required
def comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    comment.delete()
    messages.success(request, 'Comment deleted')
    return redirect('dashboard:comment_list')


@staff_member_required
def comment_reply(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    if request.method == 'POST':
        comment.admin_reply = request.POST.get('reply', '')
        comment.save()
        messages.success(request, 'Reply added')
        return redirect('dashboard:comment_list')
    context = {
        'comment': comment,
        'active_section': 'blog',
    }
    return render(request, 'admin/comment_reply.html', context)


# ===================== COUPONS =====================

@staff_member_required
def coupon_list(request):
    coupons = Coupon.objects.all().order_by('-created_at')
    context = {
        'coupons': coupons,
        'active_section': 'coupons',
    }
    return render(request, 'admin/coupon_list.html', context)


@staff_member_required
def coupon_create(request):
    if request.method == 'POST':
        form = CouponForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Coupon created')
            return redirect('dashboard:coupon_list')
    else:
        form = CouponForm()
    context = {
        'form': form,
        'is_create': True,
        'active_section': 'coupons',
    }
    return render(request, 'admin/coupon_form.html', context)


@staff_member_required
def coupon_edit(request, pk):
    coupon = get_object_or_404(Coupon, pk=pk)
    if request.method == 'POST':
        form = CouponForm(request.POST, instance=coupon)
        if form.is_valid():
            form.save()
            messages.success(request, 'Coupon updated')
            return redirect('dashboard:coupon_list')
    else:
        form = CouponForm(instance=coupon)
    context = {
        'form': form,
        'coupon': coupon,
        'is_create': False,
        'active_section': 'coupons',
    }
    return render(request, 'admin/coupon_form.html', context)


@staff_member_required
def coupon_delete(request, pk):
    coupon = get_object_or_404(Coupon, pk=pk)
    if request.method == 'POST':
        coupon.delete()
        messages.success(request, 'Coupon deleted')
        return redirect('dashboard:coupon_list')
    context = {
        'object': coupon,
        'title': f'Delete coupon "{coupon.code}"',
        'active_section': 'coupons',
    }
    return render(request, 'admin/confirm_delete.html', context)


# ===================== CONTACTS =====================

@staff_member_required
def contact_list(request):
    contacts = Contact.objects.all().order_by('-created_at')
    status = request.GET.get('status')
    if status == 'read':
        contacts = contacts.filter(is_read=True)
    elif status == 'unread':
        contacts = contacts.filter(is_read=False)
    context = {
        'contacts': contacts,
        'active_section': 'contacts',
    }
    return render(request, 'admin/contact_list.html', context)


@staff_member_required
def contact_mark_read(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    contact.is_read = not contact.is_read
    contact.save()
    return redirect('dashboard:contact_list')


@staff_member_required
def contact_delete(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    contact.delete()
    messages.success(request, 'Message deleted')
    return redirect('dashboard:contact_list')


# ===================== CUSTOM ORDERS =====================

@staff_member_required
def custom_order_list(request):
    orders = CustomOrder.objects.select_related('user').all().order_by('-created_at')
    status = request.GET.get('status')
    if status:
        orders = orders.filter(status=status)
    context = {
        'custom_orders': orders,
        'active_section': 'custom_orders',
    }
    return render(request, 'admin/custom_order_list.html', context)


@staff_member_required
def custom_order_update(request, pk):
    order = get_object_or_404(CustomOrder, pk=pk)
    if request.method == 'POST':
        form = CustomOrderForm(request.POST, request.FILES, instance=order)
        if form.is_valid():
            form.save()
            log_action(request.user, 'update', 'CustomOrder', pk, f'Updated custom order #{order.id}', get_client_ip(request))
            messages.success(request, 'Custom order updated')
            return redirect('dashboard:custom_order_list')
    else:
        form = CustomOrderForm(instance=order)
    context = {
        'form': form,
        'custom_order': order,
        'active_section': 'custom_orders',
    }
    return render(request, 'admin/custom_order_form.html', context)


@staff_member_required
def custom_order_delete(request, pk):
    order = get_object_or_404(CustomOrder, pk=pk)
    order.delete()
    messages.success(request, 'Custom order deleted')
    return redirect('dashboard:custom_order_list')


# ===================== NEWSLETTER =====================

@staff_member_required
def newsletter_list(request):
    subscribers = Newsletter.objects.all().order_by('-created_at')
    context = {
        'subscribers': subscribers,
        'active_section': 'newsletter',
    }
    return render(request, 'admin/newsletter_list.html', context)


@staff_member_required
def newsletter_delete(request, pk):
    sub = get_object_or_404(Newsletter, pk=pk)
    sub.delete()
    messages.success(request, 'Subscriber removed')
    return redirect('dashboard:newsletter_list')


@staff_member_required
def newsletter_export(request):
    import csv
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="newsletter_subscribers.csv"'
    writer = csv.writer(response)
    writer.writerow(['Email', 'Active', 'Date'])
    for s in Newsletter.objects.all():
        writer.writerow([s.email, 'Yes' if s.is_active else 'No', s.created_at])
    return response


# ===================== TESTIMONIALS =====================

@staff_member_required
def testimonial_list(request):
    testimonials = Testimonial.objects.all().order_by('display_order', '-created_at')
    context = {
        'testimonials': testimonials,
        'active_section': 'testimonials',
    }
    return render(request, 'admin/testimonial_list.html', context)


@staff_member_required
def testimonial_create(request):
    if request.method == 'POST':
        form = TestimonialForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Testimonial created')
            return redirect('dashboard:testimonial_list')
    else:
        form = TestimonialForm()
    context = {
        'form': form,
        'is_create': True,
        'active_section': 'testimonials',
    }
    return render(request, 'admin/testimonial_form.html', context)


@staff_member_required
def testimonial_edit(request, pk):
    testimonial = get_object_or_404(Testimonial, pk=pk)
    if request.method == 'POST':
        form = TestimonialForm(request.POST, request.FILES, instance=testimonial)
        if form.is_valid():
            form.save()
            messages.success(request, 'Testimonial updated')
            return redirect('dashboard:testimonial_list')
    else:
        form = TestimonialForm(instance=testimonial)
    context = {
        'form': form,
        'testimonial': testimonial,
        'is_create': False,
        'active_section': 'testimonials',
    }
    return render(request, 'admin/testimonial_form.html', context)


@staff_member_required
def testimonial_delete(request, pk):
    t = get_object_or_404(Testimonial, pk=pk)
    t.delete()
    messages.success(request, 'Testimonial deleted')
    return redirect('dashboard:testimonial_list')


# ===================== FAQ =====================

@staff_member_required
def faq_list(request):
    faqs = FAQ.objects.all().order_by('order')
    context = {
        'faqs': faqs,
        'active_section': 'faq',
    }
    return render(request, 'admin/faq_list.html', context)


@staff_member_required
def faq_create(request):
    if request.method == 'POST':
        form = FAQForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'FAQ added')
            return redirect('dashboard:faq_list')
    else:
        form = FAQForm()
    context = {
        'form': form,
        'is_create': True,
        'active_section': 'faq',
    }
    return render(request, 'admin/faq_form.html', context)


@staff_member_required
def faq_edit(request, pk):
    faq = get_object_or_404(FAQ, pk=pk)
    if request.method == 'POST':
        form = FAQForm(request.POST, instance=faq)
        if form.is_valid():
            form.save()
            messages.success(request, 'FAQ updated')
            return redirect('dashboard:faq_list')
    else:
        form = FAQForm(instance=faq)
    context = {
        'form': form,
        'faq': faq,
        'is_create': False,
        'active_section': 'faq',
    }
    return render(request, 'admin/faq_form.html', context)


@staff_member_required
def faq_delete(request, pk):
    faq = get_object_or_404(FAQ, pk=pk)
    faq.delete()
    messages.success(request, 'FAQ deleted')
    return redirect('dashboard:faq_list')


# ===================== SETTINGS =====================

@staff_member_required
def settings_view(request):
    groups = ['general', 'branding', 'payment', 'social', 'email', 'security', 'integration']
    settings_by_group = {}
    for g in groups:
        settings_by_group[g] = SiteSetting.objects.filter(group=g)

    if request.method == 'POST':
        for key, value in request.POST.items():
            if key.startswith('setting_'):
                setting_key = key.replace('setting_', '', 1)
                setting_type = request.POST.get(f'type_{setting_key}', 'text')
                SiteSetting.objects.update_or_create(
                    key=setting_key,
                    defaults={'value': value, 'setting_type': setting_type}
                )
        log_action(request.user, 'update', 'SiteSettings', description='Updated site settings', ip=get_client_ip(request))
        messages.success(request, 'Settings saved successfully')
        return redirect('dashboard:settings')

    context = {
        'settings_by_group': settings_by_group,
        'groups': groups,
        'active_section': 'settings',
    }
    return render(request, 'admin/settings.html', context)


# ===================== SEO =====================

@staff_member_required
def seo_manager(request):
    meta_settings = SiteSetting.objects.filter(group='seo')
    pages = ['homepage', 'designs', 'categories', 'blog', 'about', 'contact', 'pricing']
    if request.method == 'POST':
        for key, value in request.POST.items():
            if key.startswith('seo_'):
                setting_key = key.replace('seo_', '', 1)
                SiteSetting.objects.update_or_create(
                    key=setting_key, group='seo',
                    defaults={'value': value, 'setting_type': 'text'}
                )
        messages.success(request, 'SEO settings saved')
        return redirect('dashboard:seo_manager')
    context = {
        'meta_settings': meta_settings,
        'pages': pages,
        'active_section': 'seo',
    }
    return render(request, 'admin/seo_manager.html', context)


# ===================== HOMEPAGE =====================

@staff_member_required
def homepage_manager(request):
    sections = HomepageSection.objects.all().order_by('order')
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add':
            form = HomepageSectionForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Section added')
        elif action == 'update':
            section_id = request.POST.get('section_id')
            section = get_object_or_404(HomepageSection, pk=section_id)
            form = HomepageSectionForm(request.POST, instance=section)
            if form.is_valid():
                form.save()
                messages.success(request, 'Section updated')
        elif action == 'delete':
            section_id = request.POST.get('section_id')
            section = get_object_or_404(HomepageSection, pk=section_id)
            section.delete()
            messages.success(request, 'Section deleted')
        elif action == 'reorder':
            order_data = request.POST.get('order_data', '[]')
            try:
                order_list = json.loads(order_data)
                for idx, sid in enumerate(order_list):
                    HomepageSection.objects.filter(pk=sid).update(order=idx)
                messages.success(request, 'Sections reordered')
            except json.JSONDecodeError:
                messages.error(request, 'Invalid order data')
        return redirect('dashboard:homepage_manager')
    form = HomepageSectionForm()
    context = {
        'sections': sections,
        'form': form,
        'active_section': 'homepage',
    }
    return render(request, 'admin/homepage_manager.html', context)


# ===================== NAVIGATION =====================

@staff_member_required
def navigation_manager(request):
    links = NavigationLink.objects.filter(parent__isnull=True).prefetch_related('children').order_by('order')
    if request.method == 'POST':
        form = NavigationLinkForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Navigation link added')
            return redirect('dashboard:navigation_manager')
    else:
        form = NavigationLinkForm()
    context = {
        'links': links,
        'form': form,
        'active_section': 'navigation',
    }
    return render(request, 'admin/navigation_manager.html', context)


@staff_member_required
def navigation_edit(request, pk):
    link = get_object_or_404(NavigationLink, pk=pk)
    if request.method == 'POST':
        form = NavigationLinkForm(request.POST, instance=link)
        if form.is_valid():
            form.save()
            messages.success(request, 'Navigation link updated')
            return redirect('dashboard:navigation_manager')
    else:
        form = NavigationLinkForm(instance=link)
    context = {
        'form': form,
        'link': link,
        'active_section': 'navigation',
    }
    return render(request, 'admin/navigation_form.html', context)


@staff_member_required
def navigation_delete(request, pk):
    link = get_object_or_404(NavigationLink, pk=pk)
    link.delete()
    messages.success(request, 'Navigation link deleted')
    return redirect('dashboard:navigation_manager')


# ===================== FOOTER =====================

@staff_member_required
def footer_manager(request):
    links = FooterLink.objects.all().order_by('column', 'order')
    if request.method == 'POST':
        form = FooterLinkForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Footer link added')
            return redirect('dashboard:footer_manager')
    else:
        form = FooterLinkForm()
    context = {
        'links': links,
        'form': form,
        'active_section': 'footer',
    }
    return render(request, 'admin/footer_manager.html', context)


@staff_member_required
def footer_edit(request, pk):
    link = get_object_or_404(FooterLink, pk=pk)
    if request.method == 'POST':
        form = FooterLinkForm(request.POST, instance=link)
        if form.is_valid():
            form.save()
            messages.success(request, 'Footer link updated')
            return redirect('dashboard:footer_manager')
    else:
        form = FooterLinkForm(instance=link)
    context = {
        'form': form,
        'link': link,
        'active_section': 'footer',
    }
    return render(request, 'admin/footer_form.html', context)


@staff_member_required
def footer_delete(request, pk):
    link = get_object_or_404(FooterLink, pk=pk)
    link.delete()
    messages.success(request, 'Footer link deleted')
    return redirect('dashboard:footer_manager')


# ===================== PRICING PLANS =====================

@staff_member_required
def pricing_plan_list(request):
    plans = PremiumPlan.objects.all().order_by('price')
    context = {
        'plans': plans,
        'active_section': 'pricing_plans',
    }
    return render(request, 'admin/pricing_plan_list.html', context)


@staff_member_required
def pricing_plan_create(request):
    if request.method == 'POST':
        form = PremiumPlanForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Plan created')
            return redirect('dashboard:pricing_plan_list')
    else:
        form = PremiumPlanForm()
    context = {
        'form': form,
        'is_create': True,
        'active_section': 'pricing_plans',
    }
    return render(request, 'admin/pricing_plan_form.html', context)


@staff_member_required
def pricing_plan_edit(request, pk):
    plan = get_object_or_404(PremiumPlan, pk=pk)
    if request.method == 'POST':
        form = PremiumPlanForm(request.POST, instance=plan)
        if form.is_valid():
            form.save()
            messages.success(request, 'Plan updated')
            return redirect('dashboard:pricing_plan_list')
    else:
        form = PremiumPlanForm(instance=plan)
    context = {
        'form': form,
        'plan': plan,
        'is_create': False,
        'active_section': 'pricing_plans',
    }
    return render(request, 'admin/pricing_plan_form.html', context)


@staff_member_required
def pricing_plan_delete(request, pk):
    plan = get_object_or_404(PremiumPlan, pk=pk)
    plan.delete()
    messages.success(request, 'Plan deleted')
    return redirect('dashboard:pricing_plan_list')


# ===================== ANALYTICS =====================

@staff_member_required
def analytics(request):
    overview = get_stats()
    revenue_data = []
    for order in Order.objects.filter(status='completed').order_by('created_at'):
        month_key = order.created_at.strftime('%Y-%m')
        existing = next((d for d in revenue_data if d['month'] == month_key), None)
        if existing:
            existing['revenue'] += float(order.total)
            existing['count'] += 1
        else:
            revenue_data.append({'month': month_key, 'revenue': float(order.total), 'count': 1})

    user_registrations = []
    for user in User.objects.order_by('date_joined'):
        month_key = user.date_joined.strftime('%Y-%m')
        existing = next((d for d in user_registrations if d['month'] == month_key), None)
        if existing:
            existing['count'] += 1
        else:
            user_registrations.append({'month': month_key, 'count': 1})

    downloads_data = []
    for d in Download.objects.order_by('downloaded_at'):
        month_key = d.downloaded_at.strftime('%Y-%m')
        existing = next((x for x in downloads_data if x['month'] == month_key), None)
        if existing:
            existing['count'] += 1
        else:
            downloads_data.append({'month': month_key, 'count': 1})

    top_designs = Design.objects.order_by('-downloads')[:10]
    top_designs_data = [{
        'title': d.title, 'downloads': d.downloads,
        'views': d.view_count, 'revenue': float(d.price or 0) * d.downloads
    } for d in top_designs]

    most_viewed = Design.objects.order_by('-view_count')[:10]
    most_viewed_data = [{'title': d.title, 'views': d.view_count} for d in most_viewed]

    categories = Category.objects.annotate(count=Count('designs')).order_by('-count')

    recent_activity = SystemLog.objects.select_related('user').order_by('-created_at')[:20]

    context = {
        'overview': overview,
        'revenue_data': json.dumps(revenue_data),
        'user_registrations': json.dumps(user_registrations),
        'downloads_data': json.dumps(downloads_data),
        'top_designs': top_designs_data,
        'most_viewed': most_viewed_data,
        'categories': categories,
        'recent_activity': recent_activity,
        'active_section': 'analytics',
    }
    return render(request, 'admin/analytics.html', context)


# ===================== MEDIA =====================

@staff_member_required
def media_library(request):
    media_root = settings.MEDIA_ROOT
    files = []
    for root, dirs, filenames in os.walk(media_root):
        for f in filenames:
            path = os.path.join(root, f)
            rel_path = os.path.relpath(path, media_root)
            ext = os.path.splitext(f)[1].lower()
            size = os.path.getsize(path)
            files.append({
                'name': f,
                'path': rel_path.replace('\\', '/'),
                'size': size,
                'ext': ext,
                'modified': datetime.fromtimestamp(os.path.getmtime(path)),
            })
    files.sort(key=lambda x: x['modified'], reverse=True)

    image_exts = {'.jpg', '.jpeg', '.png', '.gif', '.svg', '.webp', '.avif'}
    video_exts = {'.mp4', '.webm', '.mov', '.avi'}
    doc_exts = {'.pdf', '.doc', '.docx', '.txt', '.md'}

    folders = MediaFolder.objects.all()

    if request.method == 'POST' and request.FILES.getlist('files'):
        for uploaded_file in request.FILES.getlist('files'):
            MediaFile.objects.create(
                file=uploaded_file,
                original_name=uploaded_file.name,
                file_type=uploaded_file.content_type or '',
                file_size=uploaded_file.size,
                uploaded_by=request.user,
            )
        messages.success(request, 'Files uploaded successfully')
        return redirect('dashboard:media_library')

    db_files = MediaFile.objects.all().order_by('-created_at')

    context = {
        'media_files': files,
        'db_files': db_files,
        'folders': folders,
        'image_exts': image_exts,
        'video_exts': video_exts,
        'doc_exts': doc_exts,
        'active_section': 'media',
    }
    return render(request, 'admin/media_library.html', context)


@staff_member_required
def media_upload(request):
    if request.method == 'POST' and request.FILES.getlist('files'):
        for uploaded_file in request.FILES.getlist('files'):
            MediaFile.objects.create(
                file=uploaded_file,
                original_name=uploaded_file.name,
                file_type=uploaded_file.content_type or '',
                file_size=uploaded_file.size,
                uploaded_by=request.user,
            )
        return JsonResponse({'status': 'success', 'message': 'Files uploaded'})
    return JsonResponse({'status': 'error', 'message': 'No files'}, status=400)


@staff_member_required
def media_delete(request, pk):
    media = get_object_or_404(MediaFile, pk=pk)
    if media.file:
        if os.path.isfile(media.file.path):
            os.remove(media.file.path)
    media.delete()
    messages.success(request, 'File deleted')
    return redirect('dashboard:media_library')


@staff_member_required
def media_folder_create(request):
    if request.method == 'POST':
        form = MediaFolderForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Folder created')
    return redirect('dashboard:media_library')


# ===================== NOTIFICATIONS =====================

@staff_member_required
def notification_list_admin(request):
    notifications = AdminNotification.objects.all().order_by('-created_at')
    context = {
        'notifications': notifications,
        'active_section': 'notifications',
    }
    return render(request, 'admin/notification_list.html', context)


@staff_member_required
def notification_create(request):
    if request.method == 'POST':
        form = AdminNotificationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Notification sent')
            return redirect('dashboard:notification_list_admin')
    else:
        form = AdminNotificationForm()
    context = {
        'form': form,
        'is_create': True,
        'active_section': 'notifications',
    }
    return render(request, 'admin/notification_form.html', context)


@staff_member_required
def notification_delete(request, pk):
    notif = get_object_or_404(AdminNotification, pk=pk)
    notif.delete()
    messages.success(request, 'Notification deleted')
    return redirect('dashboard:notification_list_admin')


# ===================== SYSTEM LOGS =====================

@staff_member_required
def system_logs(request):
    logs = SystemLog.objects.select_related('user').all().order_by('-created_at')
    action_filter = request.GET.get('action')
    if action_filter:
        logs = logs.filter(action=action_filter)
    context = {
        'logs': logs,
        'active_section': 'system_logs',
    }
    return render(request, 'admin/system_logs.html', context)


@staff_member_required
def system_logs_clear(request):
    SystemLog.objects.all().delete()
    messages.success(request, 'Logs cleared')
    return redirect('dashboard:system_logs')


# ===================== BACKUP & RESTORE =====================

@staff_member_required
def backup_list(request):
    backups = Backup.objects.all().order_by('-created_at')
    context = {
        'backups': backups,
        'active_section': 'backup',
    }
    return render(request, 'admin/backup_list.html', context)


@staff_member_required
def backup_create(request):
    if request.method == 'POST':
        import subprocess
        import tempfile
        db_path = settings.DATABASES['default']['NAME']
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_name = f'backup_{timestamp}'
        backup_dir = os.path.join(settings.MEDIA_ROOT, 'backups')
        os.makedirs(backup_dir, exist_ok=True)
        backup_path = os.path.join(backup_dir, f'{backup_name}.json')

        try:
            from django.core.management import call_command
            with open(backup_path, 'w') as f:
                call_command('dumpdata', stdout=f, exclude=['contenttypes', 'auth.Permission', 'sessions'])
            file_size = os.path.getsize(backup_path)
            size_str = f'{file_size / 1024 / 1024:.1f} MB' if file_size > 1024 * 1024 else f'{file_size / 1024:.1f} KB'
            Backup.objects.create(
                name=backup_name,
                file=f'backups/{backup_name}.json',
                size=size_str,
                type='manual',
                status='completed',
                notes=f'Backup created by {request.user.username}'
            )
            log_action(request.user, 'backup', 'Backup', description=f'Created backup: {backup_name}', ip=get_client_ip(request))
            messages.success(request, f'Backup created: {backup_name}')
        except Exception as e:
            Backup.objects.create(name=backup_name, type='manual', status='failed', notes=str(e))
            messages.error(request, f'Backup failed: {e}')
        return redirect('dashboard:backup_list')
    return redirect('dashboard:backup_list')


@staff_member_required
def backup_restore(request, pk):
    backup = get_object_or_404(Backup, pk=pk)
    if request.method == 'POST':
        try:
            from django.core.management import call_command
            from io import StringIO
            if backup.file and os.path.isfile(backup.file.path):
                with open(backup.file.path, 'r') as f:
                    call_command('loaddata', backup.file.path, verbosity=0)
                log_action(request.user, 'restore', 'Backup', pk, f'Restored from backup: {backup.name}', get_client_ip(request))
                messages.success(request, f'Database restored from {backup.name}')
            else:
                messages.error(request, 'Backup file not found')
        except Exception as e:
            messages.error(request, f'Restore failed: {e}')
        return redirect('dashboard:backup_list')
    context = {
        'backup': backup,
        'active_section': 'backup',
    }
    return render(request, 'admin/backup_restore.html', context)


@staff_member_required
def backup_delete(request, pk):
    backup = get_object_or_404(Backup, pk=pk)
    if backup.file and os.path.isfile(backup.file.path):
        os.remove(backup.file.path)
    backup.delete()
    messages.success(request, 'Backup deleted')
    return redirect('dashboard:backup_list')


# ===================== ROLES & PERMISSIONS =====================

@staff_member_required
def role_list(request):
    roles = Role.objects.prefetch_related('permissions').all().order_by('name')
    context = {
        'roles': roles,
        'active_section': 'roles',
    }
    return render(request, 'admin/role_list.html', context)


@staff_member_required
def role_create(request):
    if request.method == 'POST':
        form = RoleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Role created')
            return redirect('dashboard:role_list')
    else:
        form = RoleForm()
    context = {
        'form': form,
        'is_create': True,
        'active_section': 'roles',
    }
    return render(request, 'admin/role_form.html', context)


@staff_member_required
def role_edit(request, pk):
    role = get_object_or_404(Role, pk=pk)
    if request.method == 'POST':
        form = RoleForm(request.POST, instance=role)
        if form.is_valid():
            form.save()
            messages.success(request, 'Role updated')
            return redirect('dashboard:role_list')
    else:
        form = RoleForm(instance=role)
    context = {
        'form': form,
        'role': role,
        'is_create': False,
        'active_section': 'roles',
    }
    return render(request, 'admin/role_form.html', context)


@staff_member_required
def role_delete(request, pk):
    role = get_object_or_404(Role, pk=pk)
    if role.is_system:
        messages.error(request, 'Cannot delete system role')
        return redirect('dashboard:role_list')
    role.delete()
    messages.success(request, 'Role deleted')
    return redirect('dashboard:role_list')


@staff_member_required
def permission_list(request):
    permissions = Permission.objects.all().order_by('name')
    context = {
        'permissions': permissions,
        'active_section': 'roles',
    }
    return render(request, 'admin/permission_list.html', context)


@staff_member_required
def permission_create(request):
    if request.method == 'POST':
        form = PermissionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Permission created')
            return redirect('dashboard:permission_list')
    else:
        form = PermissionForm()
    context = {
        'form': form,
        'is_create': True,
        'active_section': 'roles',
    }
    return render(request, 'admin/permission_form.html', context)


# ===================== APPEARANCE =====================

@staff_member_required
def appearance(request):
    theme_settings = SiteSetting.objects.filter(group='appearance')
    if request.method == 'POST':
        for key, value in request.POST.items():
            if key.startswith('appearance_'):
                setting_key = key.replace('appearance_', '', 1)
                SiteSetting.objects.update_or_create(
                    key=setting_key, group='appearance',
                    defaults={'value': value, 'setting_type': 'text'}
                )
        messages.success(request, 'Appearance settings saved')
        return redirect('dashboard:appearance')
    context = {
        'theme_settings': theme_settings,
        'active_section': 'appearance',
    }
    return render(request, 'admin/appearance.html', context)


# ===================== SUBSCRIPTIONS (ADMIN) =====================

@staff_member_required
def subscription_list(request):
    from checkout.models import Subscription
    subs = Subscription.objects.select_related('user', 'plan').all().order_by('-created_at')
    status_filter = request.GET.get('status')
    if status_filter:
        subs = subs.filter(status=status_filter)
    context = {
        'subscriptions': subs,
        'active_section': 'subscriptions',
    }
    return render(request, 'admin/subscription_list.html', context)


@staff_member_required
def subscription_detail(request, pk):
    from checkout.models import Subscription, DownloadHistory
    sub = get_object_or_404(Subscription.objects.select_related('user', 'plan'), pk=pk)
    downloads = DownloadHistory.objects.filter(user=sub.user).select_related('design')[:20]
    context = {
        'subscription': sub,
        'downloads': downloads,
        'active_section': 'subscriptions',
    }
    return render(request, 'admin/subscription_detail.html', context)


@staff_member_required
def subscription_cancel_admin(request, pk):
    from checkout.models import Subscription
    sub = get_object_or_404(Subscription, pk=pk)
    if request.method == 'POST':
        sub.status = 'cancelled'
        sub.cancelled_at = timezone.now()
        sub.save(update_fields=['status', 'cancelled_at'])
        profile = getattr(sub.user, 'profile', None)
        if profile:
            profile.is_premium = False
            profile.save(update_fields=['is_premium'])
        log_action(request.user, 'update', 'Subscription', pk, f'Admin cancelled subscription for {sub.user.username}', get_client_ip(request))
        messages.success(request, 'Subscription cancelled')
        return redirect('dashboard:subscription_list')
    context = {'subscription': sub, 'active_section': 'subscriptions'}
    return render(request, 'admin/confirm_delete.html', context)


@staff_member_required
def subscription_delete(request, pk):
    from checkout.models import Subscription
    sub = get_object_or_404(Subscription, pk=pk)
    if request.method == 'POST':
        sub.delete()
        messages.success(request, 'Subscription deleted')
        return redirect('dashboard:subscription_list')
    context = {'object': sub, 'title': 'Delete Subscription', 'active_section': 'subscriptions'}
    return render(request, 'admin/confirm_delete.html', context)


# ===================== DOWNLOAD ANALYTICS (ADMIN) =====================

@staff_member_required
def download_history_list(request):
    from checkout.models import DownloadHistory
    downloads = DownloadHistory.objects.select_related('user', 'design__category').all().order_by('-created_at')
    query = request.GET.get('q')
    file_type = request.GET.get('file_type')
    sub_status = request.GET.get('subscription_status')
    if query:
        downloads = downloads.filter(Q(design__title__icontains=query) | Q(user__username__icontains=query) | Q(file_name__icontains=query))
    if file_type:
        downloads = downloads.filter(file_type__icontains=file_type)
    if sub_status:
        downloads = downloads.filter(subscription_status=sub_status)
    context = {
        'downloads': downloads,
        'active_section': 'download_analytics',
    }
    return render(request, 'admin/download_history_list.html', context)


@staff_member_required
def download_stats(request):
    from checkout.models import DownloadHistory
    from analytics.models import VisitorAnalytics, PageAnalytics
    total_downloads = DownloadHistory.objects.count()
    premium_downloads = DownloadHistory.objects.filter(is_premium=True).count()
    free_downloads = DownloadHistory.objects.filter(is_premium=False).count()
    unique_downloaders = DownloadHistory.objects.values('user').distinct().count()
    top_downloaded = DownloadHistory.objects.values('design__title', 'design_id').annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    downloads_by_date = []
    for i in range(6, -1, -1):
        day = timezone.now() - timedelta(days=i)
        count = DownloadHistory.objects.filter(created_at__date=day.date()).count()
        downloads_by_date.append({'day': day.strftime('%a'), 'count': count})
    browser_stats = DownloadHistory.objects.values('browser').annotate(count=Count('id')).order_by('-count')
    os_stats = DownloadHistory.objects.values('os').annotate(count=Count('id')).order_by('-count')
    device_stats = DownloadHistory.objects.values('device').annotate(count=Count('id')).order_by('-count')
    context = {
        'total_downloads': total_downloads,
        'premium_downloads': premium_downloads,
        'free_downloads': free_downloads,
        'unique_downloaders': unique_downloaders,
        'top_downloaded': top_downloaded,
        'downloads_by_date': json.dumps(downloads_by_date),
        'browser_stats': browser_stats,
        'os_stats': os_stats,
        'device_stats': device_stats,
        'active_section': 'download_analytics',
    }
    return render(request, 'admin/download_stats.html', context)


# ===================== EXPORT / IMPORT =====================

@staff_member_required
def export_data(request, model_name):
    import csv
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{model_name}_export.csv"'
    writer = csv.writer(response)
    if model_name == 'designs':
        writer.writerow(['ID', 'Title', 'Slug', 'Type', 'Price', 'Category', 'Downloads', 'Status', 'Created'])
        for d in Design.objects.all():
            writer.writerow([d.id, d.title, d.slug, d.type, d.price, d.category.name if d.category else '', d.downloads, d.status, d.created_at])
    elif model_name == 'users':
        writer.writerow(['ID', 'Username', 'Email', 'First Name', 'Last Name', 'Is Active', 'Is Staff', 'Date Joined'])
        for u in User.objects.all():
            writer.writerow([u.id, u.username, u.email, u.first_name, u.last_name, u.is_active, u.is_staff, u.date_joined])
    elif model_name == 'orders':
        writer.writerow(['ID', 'User', 'Subtotal', 'Discount', 'Total', 'Status', 'Payment Method', 'Created'])
        for o in Order.objects.all():
            writer.writerow([o.id, o.user.username, o.subtotal, o.discount, o.total, o.status, o.payment_method, o.created_at])
    elif model_name == 'reviews':
        writer.writerow(['ID', 'Design', 'User', 'Rating', 'Approved', 'Created'])
        for r in Review.objects.all():
            writer.writerow([r.id, r.design.title, r.user.username, r.rating, r.is_approved, r.created_at])
    return response
