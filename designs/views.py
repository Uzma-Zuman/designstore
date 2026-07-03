import mimetypes
import os
import uuid
import json
from datetime import timedelta
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q, Count, Avg, F
from django.db.models.functions import Coalesce
from django.http import JsonResponse, HttpResponse, Http404, FileResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
from .models import Design, Category, SubCategory, Tag, Review, Wishlist, Download
from accounts.models import Notification
from checkout.models import DownloadHistory, DownloadToken
from subscription.services import can_download_design, get_allowed_formats, record_usage


# ================= HELPERS =================

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')


def get_user_agent_data(request):
    ua = request.META.get('HTTP_USER_AGENT', '')
    ua_lower = ua.lower()
    device = 'desktop'
    if 'mobile' in ua_lower or 'android' in ua_lower or 'iphone' in ua_lower:
        device = 'mobile'
    elif 'tablet' in ua_lower or 'ipad' in ua_lower:
        device = 'tablet'
    browser = 'Unknown'
    if 'Chrome' in ua and 'Edg' not in ua: browser = 'Chrome'
    elif 'Firefox' in ua: browser = 'Firefox'
    elif 'Safari' in ua and 'Chrome' not in ua: browser = 'Safari'
    elif 'Edg' in ua: browser = 'Edge'
    elif 'OPR' in ua or 'Opera' in ua: browser = 'Opera'
    os_name = 'Unknown'
    if 'Windows' in ua: os_name = 'Windows'
    elif 'Mac OS' in ua or 'macOS' in ua: os_name = 'macOS'
    elif 'Linux' in ua: os_name = 'Linux'
    elif 'Android' in ua: os_name = 'Android'
    elif 'iOS' in ua or 'iPhone' in ua or 'iPad' in ua: os_name = 'iOS'
    return device, browser, os_name


def get_download_file(design):
    """Get the primary download file for a design. Checks fields in priority order."""
    field_names = [
        'download_file', 'zip_file', 'rar_file', 'fig_file', 'xd_file',
        'sketch_file', 'psd_file', 'ai_file', 'svg_file', 'pdf_file',
        'png_file', 'jpg_file', 'jpeg_file', 'webp_file', 'json_file'
    ]
    for field_name in field_names:
        field = getattr(design, field_name, None)
        if field and hasattr(field, 'path') and os.path.exists(field.path):
            return field, field_name
    return None, None


def get_file_type_label(field_name):
    labels = {
        'download_file': 'Complete Package', 'zip_file': 'ZIP Archive',
        'rar_file': 'RAR Archive', 'fig_file': 'Figma',
        'xd_file': 'Alternate Format', 'sketch_file': 'Alternate Format',
        'psd_file': 'Alternate Format', 'ai_file': 'Alternate Format',
        'svg_file': 'Export File', 'pdf_file': 'PDF',
        'png_file': 'PNG', 'jpg_file': 'JPG',
        'jpeg_file': 'JPEG', 'webp_file': 'WebP',
        'json_file': 'JSON', 'documentation_file': 'Documentation',
        'fonts_file': 'Fonts', 'assets_file': 'Assets',
    }
    return labels.get(field_name, field_name.replace('_', ' ').title())


def create_download_record(request, design, file_obj, field_name):
    device, browser, os_name = get_user_agent_data(request)
    is_premium = design.type == 'premium'
    profile = getattr(request.user, 'profile', None)
    sub_status = 'premium' if (profile and profile.is_premium) else 'free'

    token = uuid.uuid4().hex + uuid.uuid4().hex
    history = DownloadHistory.objects.create(
        user=request.user,
        design=design,
        file_name=file_obj.name if hasattr(file_obj, 'name') else '',
        file_type=get_file_type_label(field_name),
        file_size=file_obj.size if hasattr(file_obj, 'size') else 0,
        version=design.version or '',
        ip_address=get_client_ip(request),
        browser=browser,
        os=os_name,
        device=device,
        download_source='direct',
        download_method='subscription' if is_premium else 'free',
        subscription_status=sub_status,
        is_premium=is_premium,
        download_token=token,
    )

    Download.objects.create(user=request.user, design=design)
    Design.objects.filter(pk=design.pk).update(downloads=F('downloads') + 1)

    Notification.objects.create(
        user=request.user,
        type='download',
        message=f'Downloaded "{design.title}"',
        link=f'/designs/{design.id}/'
    )

    return history


def secure_file_response(file_obj, file_name=None):
    if not file_name:
        file_name = os.path.basename(file_obj.path)
    content_type, _ = mimetypes.guess_type(file_name)
    if not content_type:
        content_type = 'application/octet-stream'
    response = FileResponse(open(file_obj.path, 'rb'), content_type=content_type)
    response['Content-Disposition'] = f'attachment; filename="{file_name}"'
    response['Content-Length'] = file_obj.size
    response['X-Content-Type-Options'] = 'nosniff'
    response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response['Pragma'] = 'no-cache'
    return response


# ================= DESIGN LIST =================

def design_list(request):
    q = request.GET.get('q', '')
    type_filter = request.GET.get('type', '')
    category_slug = request.GET.get('category', '')
    sort = request.GET.get('sort', 'newest')
    tag_slug = request.GET.get('tag', '')

    base = Design.objects.filter(is_active=True).select_related('category').prefetch_related('tags')

    designs = base
    if q:
        designs = designs.filter(
            Q(title__icontains=q) |
            Q(description__icontains=q) |
            Q(category__name__icontains=q)
        )
    if type_filter in ('free', 'premium'):
        designs = designs.filter(type=type_filter)
    if category_slug:
        designs = designs.filter(category__slug=category_slug)
    if tag_slug:
        designs = designs.filter(tags__slug=tag_slug)

    sort_map = {
        'newest': '-created_at', 'oldest': 'created_at', 'popular': '-downloads',
        'title': 'title', 'price_asc': 'price', 'price_desc': '-price', 'rated': '-rating_avg',
    }
    designs = designs.order_by(sort_map.get(sort, '-created_at'))

    paginator = Paginator(designs, 12)
    page = request.GET.get('page', 1)
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    categories = Category.objects.filter(is_active=True)
    tags = Tag.objects.all()
    featured = base.filter(type='premium').order_by('-rating_avg', '-downloads')[:8]
    free_designs = base.filter(type='free').order_by('-downloads')[:8]
    premium_designs = base.filter(type='premium').order_by('-created_at')[:8]
    trending = base.order_by('-downloads')[:8]
    recent = base.order_by('-created_at')[:8]
    popular = base.annotate(rc=Count('reviews')).order_by('-rc', '-downloads')[:8]

    context = {
        'page_obj': page_obj, 'categories': categories, 'tags': tags,
        'current_type': type_filter, 'current_category': category_slug,
        'current_tag': tag_slug, 'current_sort': sort, 'query': q,
        'is_paginated': paginator.num_pages > 1, 'designs_count': paginator.count,
        'featured': featured, 'free_designs': free_designs,
        'premium_designs': premium_designs, 'trending': trending,
        'recent': recent, 'popular': popular,
    }
    return render(request, 'designs/design_list.html', context)


# ================= DESIGN DETAIL =================

def design_detail(request, id):
    design = get_object_or_404(
        Design.objects.select_related('category').prefetch_related('tags', 'gallery'),
        id=id, is_active=True
    )
    related = Design.objects.filter(category=design.category, is_active=True).exclude(id=design.id).select_related('category')[:4]
    reviews = Review.objects.filter(design=design, is_approved=True).select_related('user')[:10]
    review_aggregate = Review.objects.filter(design=design, is_approved=True).aggregate(
        avg_rating=Coalesce(Avg('rating'), 0.0), review_count=Count('id')
    )
    features = design.features or []
    whats_included = design.whats_included or []
    gallery_images = design.gallery.all()

    is_in_wishlist = False
    if request.user.is_authenticated:
        is_in_wishlist = design.wishlist_records.filter(user=request.user).exists()

    has_premium_access = False
    if request.user.is_authenticated:
        profile = getattr(request.user, 'profile', None)
        has_premium_access = profile and profile.is_premium

    available_files = []
    file_fields = [
        'download_file', 'zip_file', 'rar_file', 'fig_file', 'xd_file',
        'sketch_file', 'psd_file', 'ai_file', 'svg_file', 'pdf_file',
        'png_file', 'jpg_file', 'jpeg_file', 'webp_file', 'json_file',
        'documentation_file', 'fonts_file', 'assets_file'
    ]
    for fname in file_fields:
        field = getattr(design, fname, None)
        if field and hasattr(field, 'url') and field.url:
            available_files.append({
                'name': get_file_type_label(fname),
                'field': fname,
                'url': field.url,
                'size': field.size if hasattr(field, 'size') else 0,
            })

    faq_items = [
        {'q': 'What file formats are included?', 'a': 'Each design includes Figma source files (.fig) along with available export formats such as PNG, SVG, PDF, and JPG. Check the "Files Included" section above for the complete list.'},
        {'q': 'Can I use this design commercially?', 'a': 'Yes. Premium designs include a commercial license allowing use in client projects, SaaS products, and startup interfaces. Free designs may have attribution requirements.'},
        {'q': 'Do I get updates after purchase?', 'a': 'Yes. Every purchased design receives free lifetime updates. We continuously improve our resources with new screens and component refinements.'},
        {'q': 'What if I need help with the file?', 'a': 'Our support team is here to help. Contact us and we\'ll assist you with any questions about the design file, components, or customization.'},
    ]
    context = {
        'design': design, 'related': related, 'reviews': reviews,
        'features': features, 'whats_included': whats_included,
        'gallery_images': gallery_images,
        'avg_rating': review_aggregate['avg_rating'],
        'review_count': review_aggregate['review_count'],
        'is_in_wishlist': is_in_wishlist,
        'has_premium_access': has_premium_access,
        'available_files': available_files,
        'faq_items': faq_items,
        'rating_range': range(int(review_aggregate['avg_rating'])),
        'rating_empty': range(5 - int(review_aggregate['avg_rating'])),
        'breadcrumbs': [
            {'title': 'Home', 'url': '/'},
            {'title': 'Explore', 'url': '/designs/'},
            {'title': design.category.name if design.category else 'Designs', 'url': design.category.get_absolute_url() if design.category else '/designs/'},
            {'title': design.title, 'url': ''},
        ],
    }
    Design.objects.filter(pk=design.pk).update(view_count=F('view_count') + 1)
    return render(request, 'designs/design_detail.html', context)


# ================= CATEGORY DETAIL =================

def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    designs = Design.objects.filter(category=category, is_active=True).select_related('category')
    sort = request.GET.get('sort', 'newest')
    type_filter = request.GET.get('type', '')
    if type_filter in ('free', 'premium'):
        designs = designs.filter(type=type_filter)
    sort_map = {'newest': '-created_at', 'popular': '-downloads', 'title': 'title', 'price_asc': 'price', 'price_desc': '-price'}
    designs = designs.order_by(sort_map.get(sort, '-created_at'))
    paginator = Paginator(designs, 12)
    page = request.GET.get('page', 1)
    try: page_obj = paginator.page(page)
    except (PageNotAnInteger, EmptyPage): page_obj = paginator.page(1)
    related_categories = Category.objects.filter(is_active=True).exclude(id=category.id)[:4]
    subcategories = SubCategory.objects.filter(category=category, is_active=True).order_by('display_order')
    collection_items = [
        {'title': d.title, 'url': d.get_absolute_url()} for d in page_obj
    ]
    context = {
        'category': category, 'page_obj': page_obj,
        'current_type': type_filter, 'current_sort': sort,
        'is_paginated': paginator.num_pages > 1, 'related_categories': related_categories,
        'subcategories': subcategories,
        'collection_items': collection_items,
        'breadcrumbs': [
            {'title': 'Home', 'url': '/'},
            {'title': 'Categories', 'url': '/categories/'},
            {'title': category.name, 'url': ''},
        ],
    }
    return render(request, 'designs/category_detail.html', context)


# ================= SUBCATEGORY DETAIL =================

def subcategory_detail(request, cat_slug, sub_slug):
    category = get_object_or_404(Category, slug=cat_slug, is_active=True)
    subcategory = get_object_or_404(SubCategory, slug=sub_slug, category=category, is_active=True)
    designs = Design.objects.filter(sub_category=subcategory, is_active=True).select_related('category', 'sub_category')
    sort = request.GET.get('sort', 'newest')
    type_filter = request.GET.get('type', '')
    if type_filter in ('free', 'premium'):
        designs = designs.filter(type=type_filter)
    sort_map = {'newest': '-created_at', 'popular': '-downloads', 'title': 'title', 'price_asc': 'price', 'price_desc': '-price'}
    designs = designs.order_by(sort_map.get(sort, '-created_at'))
    paginator = Paginator(designs, 12)
    page = request.GET.get('page', 1)
    try: page_obj = paginator.page(page)
    except (PageNotAnInteger, EmptyPage): page_obj = paginator.page(1)
    related_subs = SubCategory.objects.filter(category=category, is_active=True).exclude(id=subcategory.id)[:4]
    context = {
        'category': category,
        'subcategory': subcategory,
        'page_obj': page_obj,
        'current_type': type_filter,
        'current_sort': sort,
        'is_paginated': paginator.num_pages > 1,
        'related_subs': related_subs,
        'breadcrumbs': [
            {'title': 'Home', 'url': '/'},
            {'title': 'Categories', 'url': '/categories/'},
            {'title': category.name, 'url': category.get_absolute_url()},
            {'title': subcategory.name, 'url': ''},
        ],
    }
    return render(request, 'designs/subcategory_detail.html', context)


# ================= ADD REVIEW =================

@login_required
def add_review(request, id):
    design = get_object_or_404(Design, id=id, is_active=True)
    if Review.objects.filter(design=design, user=request.user).exists():
        messages.warning(request, 'You have already reviewed this design.')
        return redirect('designs:design_detail', id=design.id)
    if request.method == 'POST':
        rating = request.POST.get('rating')
        text = request.POST.get('text', '').strip()
        if not rating or not rating.isdigit():
            messages.error(request, 'Please select a rating.')
            return redirect('designs:design_detail', id=design.id)
        rating = int(rating)
        if rating < 1 or rating > 5:
            messages.error(request, 'Rating must be between 1 and 5.')
            return redirect('designs:design_detail', id=design.id)
        if not text:
            messages.error(request, 'Please write a review.')
            return redirect('designs:design_detail', id=design.id)
        Review.objects.create(design=design, user=request.user, rating=rating, text=text, is_approved=False)
        agg = Review.objects.filter(design=design, is_approved=True).aggregate(avg=Avg('rating'), count=Count('id'))
        if agg['count']:
            design.rating_avg = round(agg['avg'] or 0, 1)
            design.rating_count = agg['count']
        else:
            design.rating_avg = 0
            design.rating_count = 0
        design.save(update_fields=['rating_avg', 'rating_count'])
        messages.success(request, 'Review submitted! It will appear after approval.')
        return redirect('designs:design_detail', id=design.id)
    return redirect('designs:design_detail', id=design.id)


# ================= WISHLIST TOGGLE =================

@login_required
def wishlist_toggle(request, id):
    design = get_object_or_404(Design, id=id, is_active=True)
    wishlist_item = Wishlist.objects.filter(user=request.user, design=design)
    if wishlist_item.exists():
        wishlist_item.delete()
        Design.objects.filter(pk=design.pk).update(wishlist_count=F('wishlist_count') - 1)
        return JsonResponse({'status': 'removed', 'message': 'Removed from wishlist'})
    else:
        Wishlist.objects.create(user=request.user, design=design)
        Design.objects.filter(pk=design.pk).update(wishlist_count=F('wishlist_count') + 1)
        Notification.objects.create(user=request.user, type='wishlist', message=f'Added "{design.title}" to your wishlist')
        return JsonResponse({'status': 'added', 'message': 'Added to wishlist'})


# ================= SECURE DOWNLOAD SYSTEM =================

@login_required
def download_design(request, id):
    design = get_object_or_404(Design, id=id, is_active=True)

    allowed, reason, data = can_download_design(request.user, design)
    if not allowed:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'error': data.get('message', 'Download limit reached.'),
                'upgrade_reason': reason,
                'upgrade_data': data,
            }, status=403)
        messages.warning(request, data.get('message', 'Upgrade to access this download.'))
        if reason == 'premium_required':
            return redirect('core:pricing')
        return redirect('subscription:plans')

    file_obj, field_name = get_download_file(design)
    if not file_obj:
        if design.external_download_link:
            create_download_record(request, design, type('obj', (), {'name': 'External Link', 'size': 0})(), 'external')
            return redirect(design.external_download_link)
        if design.figma_link:
            create_download_record(request, design, type('obj', (), {'name': 'Figma Link', 'size': 0})(), 'figma')
            return redirect(design.figma_link)
        if design.google_drive_link:
            return redirect(design.google_drive_link)
        if design.dropbox_link:
            return redirect(design.dropbox_link)
        if design.mega_link:
            return redirect(design.mega_link)
        messages.error(request, 'Download file not available for this design.')
        return redirect('designs:design_detail', id=design.id)

    create_download_record(request, design, file_obj, field_name)
    record_usage(request.user, 'download', design=design, format=field_name,
                  ip_address=get_client_ip(request))
    return secure_file_response(file_obj)


@login_required
def download_file_type(request, id, file_type):
    design = get_object_or_404(Design, id=id, is_active=True)

    allowed, reason, data = can_download_design(request.user, design)
    if not allowed:
        return JsonResponse({
            'error': data.get('message', 'Download limit reached.'),
            'upgrade_reason': reason,
            'upgrade_data': data,
        }, status=403)

    allowed_formats = get_allowed_formats(request.user)
    format_map = {
        'fig_file': 'figma', 'svg_file': 'svg', 'pdf_file': 'pdf',
        'png_file': 'png', 'jpg_file': 'jpg', 'jpeg_file': 'jpg',
        'zip_file': 'zip', 'ai_file': 'ai', 'psd_file': 'psd',
        'sketch_file': 'sketch', 'xd_file': 'xd',
    }
    format_key = format_map.get(file_type, file_type)
    if allowed_formats and format_key not in allowed_formats:
        return JsonResponse({'error': 'Your plan does not support this file format.'}, status=403)

    valid_fields = [
        'download_file', 'zip_file', 'rar_file', 'fig_file', 'xd_file',
        'sketch_file', 'psd_file', 'ai_file', 'svg_file', 'pdf_file',
        'png_file', 'jpg_file', 'jpeg_file', 'webp_file', 'json_file',
        'documentation_file', 'fonts_file', 'assets_file'
    ]
    if file_type not in valid_fields:
        raise Http404('Invalid file type')

    file_obj = getattr(design, file_type, None)
    if not file_obj or not hasattr(file_obj, 'path') or not os.path.exists(file_obj.path):
        messages.error(request, 'File not available.')
        return redirect('designs:design_detail', id=design.id)

    create_download_record(request, design, file_obj, file_type)
    record_usage(request.user, 'download', design=design, format=file_type,
                  ip_address=get_client_ip(request))
    return secure_file_response(file_obj)


@login_required
def download_token(request, token):
    download_token = get_object_or_404(DownloadToken, token=token)
    if download_token.user != request.user:
        messages.error(request, 'This download link does not belong to you.')
        return redirect('core:home')
    if not download_token.is_valid:
        messages.error(request, 'Download link has expired or already used.')
        return redirect('core:home')
    design = download_token.design
    allowed, reason, data = can_download_design(request.user, design)
    if not allowed:
        messages.warning(request, data.get('message', 'Download limit reached.'))
        return redirect('subscription:plans')
    file_obj, field_name = get_download_file(design)
    if not file_obj:
        messages.error(request, 'File not available.')
        return redirect('designs:design_detail', id=design.id)
    download_token.is_used = True
    download_token.used_at = timezone.now()
    download_token.save(update_fields=['is_used', 'used_at'])
    create_download_record(request, design, file_obj, field_name)
    return secure_file_response(file_obj)


@login_required
def download_package(request, id):
    """Package all available files into a ZIP for download."""
    design = get_object_or_404(Design, id=id, is_active=True)
    allowed, reason, data = can_download_design(request.user, design)
    if not allowed:
        return JsonResponse({
            'error': data.get('message', 'Download limit reached.'),
            'upgrade_reason': reason,
            'upgrade_data': data,
        }, status=403)

    import io
    import zipfile

    file_fields = [
        'download_file', 'zip_file', 'rar_file', 'fig_file', 'xd_file',
        'sketch_file', 'psd_file', 'ai_file', 'svg_file', 'pdf_file',
        'png_file', 'jpg_file', 'jpeg_file', 'webp_file', 'json_file',
        'documentation_file', 'fonts_file', 'assets_file'
    ]

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        for fname in file_fields:
            field = getattr(design, fname, None)
            if field and hasattr(field, 'path') and os.path.exists(field.path):
                arcname = os.path.basename(field.path)
                zf.write(field.path, arcname)

    buf.seek(0)
    create_download_record(request, design, type('obj', (), {'name': f'{design.slug}.zip', 'size': buf.getbuffer().nbytes})(), 'zip_package')
    record_usage(request.user, 'download', design=design, format='zip_package',
                  ip_address=get_client_ip(request))
    response = FileResponse(buf, content_type='application/zip')
    response['Content-Disposition'] = f'attachment; filename="{design.slug}-package.zip"'
    response['Content-Length'] = buf.getbuffer().nbytes
    return response


# ================= DOWNLOAD HISTORY =================

@login_required
def download_history_view(request):
    downloads = DownloadHistory.objects.filter(user=request.user).select_related('design__category').order_by('-created_at')
    query = request.GET.get('q')
    file_type = request.GET.get('file_type')
    if query:
        downloads = downloads.filter(Q(design__title__icontains=query) | Q(file_name__icontains=query))
    if file_type:
        downloads = downloads.filter(file_type__icontains=file_type)
    paginator = Paginator(downloads, 20)
    page = request.GET.get('page', 1)
    try: page_obj = paginator.page(page)
    except: page_obj = paginator.page(1)
    context = {
        'page_obj': page_obj,
        'is_paginated': paginator.num_pages > 1,
        'active_section': 'downloads',
    }
    return render(request, 'accounts/download_history.html', context)


# ================= SEARCH =================

def search(request):
    q = request.GET.get('q', '').strip()
    results = {'designs': [], 'categories': [], 'blogs': []}
    if q:
        results['designs'] = Design.objects.filter(
            Q(title__icontains=q) | Q(description__icontains=q) | Q(tags__name__icontains=q),
            is_active=True
        ).select_related('category').distinct()[:12]
        results['categories'] = Category.objects.filter(Q(name__icontains=q) | Q(description__icontains=q))[:6]
        from blog.models import Blog
        results['blogs'] = Blog.objects.filter(
            Q(title__icontains=q) | Q(content__icontains=q) | Q(excerpt__icontains=q), is_published=True
        ).select_related('author')[:6]
    context = {'query': q, 'designs': results['designs'], 'categories': results['categories'], 'blogs': results['blogs']}
    return render(request, 'designs/search_results.html', context)


def live_search(request):
    q = request.GET.get('q', '').strip()
    data = {'designs': [], 'categories': [], 'blogs': []}
    if len(q) >= 2:
        designs = Design.objects.filter(
            Q(title__icontains=q) | Q(description__icontains=q) | Q(tags__name__icontains=q), is_active=True
        ).select_related('category').distinct()[:5]
        categories = Category.objects.filter(Q(name__icontains=q) | Q(description__icontains=q))[:3]
        from blog.models import Blog
        blogs = Blog.objects.filter(Q(title__icontains=q) | Q(content__icontains=q) | Q(excerpt__icontains=q), is_published=True)[:3]
        for d in designs:
            data['designs'].append({'id': d.id, 'title': d.title, 'slug': d.slug, 'type': d.type, 'price': str(d.price), 'category': d.category.name if d.category else '', 'image': d.preview_image.url if d.preview_image else ''})
        for c in categories:
            data['categories'].append({'name': c.name, 'slug': c.slug})
        for b in blogs:
            data['blogs'].append({'title': b.title, 'slug': b.slug})
    return JsonResponse(data)
