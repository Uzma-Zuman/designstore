from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET
from django.contrib import messages
from django.db.models import Count, Q, F, Sum
from django.utils import timezone
from django.core.paginator import Paginator
from django.template.loader import render_to_string
import json, uuid

from .models import (
    AIPrompt, AIPromptCategory, AIDesign, AIDesignVersion,
    AIDesignTemplate, AIDesignAnalytics, AIDesignShare,
    AICollection, AIFolder, AIGenerationLog
)
from subscription.services import can_use_ai_generation, can_regenerate, record_usage


PROMPT_EXAMPLES = [
    {'text': 'Create a modern fintech dashboard', 'icon': 'ri-bank-line', 'color': '#10B981'},
    {'text': 'Generate a food delivery mobile app', 'icon': 'ri-restaurant-line', 'color': '#F97316'},
    {'text': 'Design a healthcare landing page', 'icon': 'ri-heart-pulse-line', 'color': '#EF4444'},
    {'text': 'Create an AI chatbot dashboard', 'icon': 'ri-robot-2-line', 'color': '#8B5CF6'},
    {'text': 'Build a SaaS analytics dashboard', 'icon': 'ri-bar-chart-line', 'color': '#3B82F6'},
    {'text': 'Design an e-commerce mobile app', 'icon': 'ri-shopping-cart-2-line', 'color': '#F59E0B'},
    {'text': 'Create a CRM dashboard interface', 'icon': 'ri-user-3-line', 'color': '#22D3EE'},
    {'text': 'Build an education learning app', 'icon': 'ri-graduation-cap-line', 'color': '#EC4899'},
]

POPULAR_PROMPTS = [
    'SaaS Dashboard', 'Fintech Dashboard', 'Banking App',
    'CRM Dashboard', 'AI Landing Page', 'Food Delivery App',
    'E-commerce UI', 'Healthcare Landing Page', 'Admin Panel',
    'Chat Interface', 'Analytics Dashboard', 'Portfolio Website',
]


def ai_generator_home(request):
    featured_prompts = AIPrompt.objects.filter(is_featured=True)[:12]
    popular_prompts = AIPrompt.objects.filter(is_popular=True)[:12]
    categories = AIPromptCategory.objects.all()
    templates = AIDesignTemplate.objects.filter(is_active=True)[:6]
    featured_designs = AIDesign.objects.exclude(
        Q(user=request.user) if request.user.is_authenticated else Q(id__in=[])
    ).filter(status='completed')[:8]

    recent_generations = []
    user_generations_count = 0
    collections = []
    folders = []
    if request.user.is_authenticated:
        recent_generations = AIDesign.objects.filter(user=request.user)[:10]
        user_generations_count = AIDesign.objects.filter(user=request.user).count()
        collections = AICollection.objects.filter(user=request.user)
        folders = AIFolder.objects.filter(user=request.user, parent__isnull=True)

    allowed, ai_reason, ai_data = can_use_ai_generation(request.user) if request.user.is_authenticated else (True, '', {})

    context = {
        'featured_prompts': featured_prompts,
        'popular_prompts': popular_prompts,
        'prompt_examples': PROMPT_EXAMPLES,
        'popular_prompts_list': POPULAR_PROMPTS,
        'recent_generations': recent_generations,
        'featured_designs': featured_designs,
        'categories': categories,
        'templates': templates,
        'collections': collections,
        'folders': folders,
        'user_generations_count': user_generations_count,
        'ai_allowed': allowed,
        'ai_reason': ai_reason,
        'ai_data': ai_data,
        'remaining_free': ai_data.get('remaining', 3) if not allowed else -1,
    }
    return render(request, 'ai_generator/index.html', context)


def ai_studio(request):
    prompt_examples = PROMPT_EXAMPLES + [
        {'text': 'Design a portfolio website', 'icon': 'ri-user-heart-line'},
        {'text': 'Create a weather app UI', 'icon': 'ri-cloud-line'},
        {'text': 'Generate a music player interface', 'icon': 'ri-music-2-line'},
        {'text': 'Build a social media feed', 'icon': 'ri-share-line'},
        {'text': 'Design an admin panel page', 'icon': 'ri-admin-line'},
        {'text': 'Create a pricing page', 'icon': 'ri-price-tag-3-line'},
    ]

    recent_generations = []
    folders = []
    collections = []
    user_generations_count = 0
    allowed = True
    ai_reason = ''
    ai_data = {}

    if request.user.is_authenticated:
        recent_generations = AIDesign.objects.filter(user=request.user)[:20]
        user_generations_count = AIDesign.objects.filter(user=request.user).count()
        collections = AICollection.objects.filter(user=request.user)
        folders = AIFolder.objects.filter(user=request.user, parent__isnull=True)
        allowed, ai_reason, ai_data = can_use_ai_generation(request.user)

    context = {
        'prompt_examples': prompt_examples,
        'recent_generations': recent_generations,
        'folders': folders,
        'collections': collections,
        'user_generations_count': user_generations_count,
        'ai_allowed': allowed,
        'ai_reason': ai_reason,
        'ai_data': ai_data,
        'remaining_free': ai_data.get('remaining', 3) if not allowed else -1,
    }
    return render(request, 'ai_generator/ai_studio.html', context)


@login_required
def my_designs(request):
    designs = AIDesign.objects.filter(user=request.user)
    search = request.GET.get('search', '')
    design_type = request.GET.get('type', '')
    sort = request.GET.get('sort', '-created_at')
    favorite = request.GET.get('favorite', '')
    collection_id = request.GET.get('collection', '')

    if search:
        designs = designs.filter(Q(prompt__icontains=search) | Q(tags__icontains=search))
    if design_type:
        designs = designs.filter(design_type=design_type)
    if favorite == '1':
        designs = designs.filter(is_favorite=True)
    if collection_id:
        designs = designs.filter(collection_id=collection_id)

    valid_sorts = ['-created_at', 'created_at', '-downloads', 'downloads', '-version', 'prompt']
    if sort in valid_sorts:
        designs = designs.order_by(sort)
    else:
        designs = designs.order_by('-created_at')

    paginator = Paginator(designs, 24)
    page = request.GET.get('page', 1)
    designs_page = paginator.get_page(page)

    design_types = AIDesign.DESIGN_TYPE_CHOICES
    collections = AICollection.objects.filter(user=request.user)

    context = {
        'designs': designs_page,
        'search': search,
        'design_types': design_types,
        'collections': collections,
        'current_type': design_type,
        'current_sort': sort,
        'current_favorite': favorite,
        'current_collection': collection_id,
    }
    return render(request, 'ai_generator/my_designs.html', context)


@login_required
def design_detail(request, design_id):
    design = get_object_or_404(AIDesign, id=design_id, user=request.user)
    versions = design.versions.all()
    analytics, _ = AIDesignAnalytics.objects.get_or_create(design=design)
    analytics.views = F('views') + 1
    analytics.last_viewed = timezone.now()
    analytics.save(update_fields=['views', 'last_viewed'])

    context = {
        'design': design,
        'versions': versions,
        'analytics': analytics,
    }
    return render(request, 'ai_generator/design_detail.html', context)


@login_required
def prompt_library(request):
    categories = AIPromptCategory.objects.annotate(prompt_count=Count('prompts'))
    selected_category = request.GET.get('category', '')
    search = request.GET.get('search', '')
    difficulty = request.GET.get('difficulty', '')

    prompts = AIPrompt.objects.all()
    if selected_category:
        prompts = prompts.filter(category__slug=selected_category)
    if search:
        prompts = prompts.filter(text__icontains=search)
    if difficulty:
        prompts = prompts.filter(difficulty=difficulty)

    prompts = prompts.order_by('-is_featured', '-usage_count')

    paginator = Paginator(prompts, 30)
    page = request.GET.get('page', 1)
    prompts_page = paginator.get_page(page)

    context = {
        'categories': categories,
        'prompts': prompts_page,
        'selected_category': selected_category,
        'search': search,
        'difficulty': difficulty,
    }
    return render(request, 'ai_generator/prompt_library.html', context)


@login_required
@require_POST
@csrf_exempt
def generate_design(request):
    prompt = request.POST.get('prompt', '').strip()
    design_type = request.POST.get('design_type', 'other')
    model_used = request.POST.get('model', 'DesignAI v2.0')

    if not prompt:
        return JsonResponse({'error': 'Prompt is required.'}, status=400)

    allowed, reason, data = can_use_ai_generation(request.user)
    if not allowed:
        return JsonResponse({
            'error': data.get('message', 'AI generation limit reached.'),
            'upgrade_reason': reason,
            'upgrade_data': data,
            'upgrade_url': '/subscription/plans/',
        }, status=403)

    design = AIDesign.objects.create(
        user=request.user,
        prompt=prompt,
        design_type=design_type,
        status='generating',
    )

    AIGenerationLog.objects.create(
        user=request.user,
        prompt=prompt,
        design_type=design_type,
        model_used=model_used,
        status='started',
    )

    record_usage(request.user, 'ai_generation', prompt=prompt, metadata={'design_id': design.id, 'model_used': model_used})

    record_usage(request.user, 'regeneration', prompt=design.prompt,
                  metadata={'design_id': design.id, 'version': design.version})

    return JsonResponse({
        'design_id': design.id,
        'status': 'generating',
        'new_version': design.version,
    })


@login_required
@require_POST
@csrf_exempt
def save_design(request, design_id):
    design = get_object_or_404(AIDesign, id=design_id, user=request.user)
    design.is_saved = not design.is_saved
    design.save(update_fields=['is_saved'])
    return JsonResponse({'status': 'ok', 'is_saved': design.is_saved})


@login_required
@require_POST
@csrf_exempt
def favorite_design(request, design_id):
    design = get_object_or_404(AIDesign, id=design_id, user=request.user)
    design.is_favorite = not design.is_favorite
    design.save(update_fields=['is_favorite'])
    return JsonResponse({'status': 'ok', 'is_favorite': design.is_favorite})


@login_required
@require_POST
@csrf_exempt
def delete_design(request, design_id):
    design = get_object_or_404(AIDesign, id=design_id, user=request.user)
    design.delete()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'ok'})
    messages.success(request, 'Design deleted.')
    return redirect('ai_generator:my_designs')


@login_required
@require_POST
@csrf_exempt
def regenerate_design(request, design_id):
    design = get_object_or_404(AIDesign, id=design_id, user=request.user)

    allowed, reason, data = can_regenerate(request.user, design)
    if not allowed:
        return JsonResponse({
            'error': data.get('message', 'Regeneration limit reached.'),
            'upgrade_reason': reason,
            'upgrade_data': data,
            'upgrade_url': '/subscription/plans/',
        }, status=403)

    AIDesignVersion.objects.create(
        design=design,
        prompt=design.prompt,
        version_number=design.version,
        changes_summary='Auto-saved before regeneration',
    )
    design.version += 1
    design.status = 'generating'
    design.save(update_fields=['version', 'status'])

    return JsonResponse({
        'design_id': design.id,
        'status': 'generating',
        'new_version': design.version,
    })


@login_required
@require_POST
@csrf_exempt
def edit_prompt(request, design_id):
    design = get_object_or_404(AIDesign, id=design_id, user=request.user)
    new_prompt = request.POST.get('prompt', '').strip()
    if not new_prompt:
        return JsonResponse({'error': 'Prompt is required.'}, status=400)

    AIDesignVersion.objects.create(
        design=design,
        prompt=design.prompt,
        version_number=design.version,
        changes_summary=f'Prompt edited: {design.prompt[:30]}...',
    )

    design.prompt = new_prompt
    design.version += 1
    design.status = 'generating'
    design.save(update_fields=['prompt', 'version', 'status', 'updated_at'])

    return JsonResponse({
        'design_id': design.id,
        'status': 'generating',
        'new_version': design.version,
    })


@login_required
@require_POST
@csrf_exempt
def bulk_action(request):
    action = request.POST.get('action', '')
    design_ids = request.POST.getlist('design_ids[]')
    if not design_ids:
        return JsonResponse({'error': 'No designs selected.'}, status=400)

    designs = AIDesign.objects.filter(id__in=design_ids, user=request.user)

    if action == 'delete':
        count = designs.count()
        designs.delete()
        return JsonResponse({'status': 'ok', 'message': f'{count} design(s) deleted.'})
    elif action == 'favorite':
        designs.update(is_favorite=True)
        return JsonResponse({'status': 'ok'})
    elif action == 'unfavorite':
        designs.update(is_favorite=False)
        return JsonResponse({'status': 'ok'})
    elif action == 'save':
        designs.update(is_saved=True)
        return JsonResponse({'status': 'ok'})
    elif action == 'move':
        collection_id = request.POST.get('collection_id', '')
        if collection_id:
            collection = get_object_or_404(AICollection, id=collection_id, user=request.user)
            designs.update(collection=collection)
            return JsonResponse({'status': 'ok'})

    return JsonResponse({'error': 'Invalid action.'}, status=400)


@login_required
@require_POST
@csrf_exempt
def create_collection(request):
    name = request.POST.get('name', '').strip()
    if not name:
        return JsonResponse({'error': 'Collection name is required.'}, status=400)
    collection = AICollection.objects.create(user=request.user, name=name)
    return JsonResponse({'status': 'ok', 'collection_id': collection.id, 'name': collection.name})


@login_required
@require_POST
@csrf_exempt
def delete_collection(request, collection_id):
    collection = get_object_or_404(AICollection, id=collection_id, user=request.user)
    collection.delete()
    return JsonResponse({'status': 'ok'})


@login_required
@require_POST
@csrf_exempt
def create_folder(request):
    name = request.POST.get('name', '').strip()
    parent_id = request.POST.get('parent_id', '')
    if not name:
        return JsonResponse({'error': 'Folder name is required.'}, status=400)
    folder = AIFolder.objects.create(
        user=request.user,
        name=name,
        parent_id=parent_id if parent_id else None,
    )
    return JsonResponse({'status': 'ok', 'folder_id': folder.id, 'name': folder.name})


@login_required
@require_POST
@csrf_exempt
def delete_folder(request, folder_id):
    folder = get_object_or_404(AIFolder, id=folder_id, user=request.user)
    folder.delete()
    return JsonResponse({'status': 'ok'})


@login_required
@require_POST
@csrf_exempt
def share_design(request, design_id):
    design = get_object_or_404(AIDesign, id=design_id, user=request.user)
    is_public = request.POST.get('is_public', 'true') == 'true'
    allow_download = request.POST.get('allow_download', 'true') == 'true'
    allow_fork = request.POST.get('allow_fork', 'false') == 'true'

    share, created = AIDesignShare.objects.get_or_create(
        design=design,
        defaults={
            'is_public': is_public,
            'allow_download': allow_download,
            'allow_fork': allow_fork,
        }
    )
    if not created:
        share.is_public = is_public
        share.allow_download = allow_download
        share.allow_fork = allow_fork
        share.save(update_fields=['is_public', 'allow_download', 'allow_fork'])

    if design.analytics.exists():
        design.analytics.update(shares=F('shares') + 1)

    return JsonResponse({
        'status': 'ok',
        'share_url': request.build_absolute_uri(f'/ai-generator/shared/{share.share_uuid}/'),
        'share_uuid': str(share.share_uuid),
    })


@require_GET
def shared_design(request, share_uuid):
    share = get_object_or_404(AIDesignShare, share_uuid=share_uuid, is_public=True)
    if share.is_expired():
        return render(request, 'ai_generator/shared_expired.html', status=410)
    share.views += 1
    share.save(update_fields=['views'])

    context = {
        'design': share.design,
        'share': share,
        'allow_download': share.allow_download,
        'allow_fork': share.allow_fork,
    }
    return render(request, 'ai_generator/shared_design.html', context)


@login_required
@require_POST
@csrf_exempt
def record_download(request, design_id):
    design = get_object_or_404(AIDesign, id=design_id, user=request.user)
    fmt = request.POST.get('format', 'png')
    design.downloads = F('downloads') + 1
    design.save(update_fields=['downloads'])

    analytics, _ = AIDesignAnalytics.objects.get_or_create(design=design)
    field_map = {
        'png': 'downloads_png',
        'jpg': 'downloads_jpg',
        'jpeg': 'downloads_jpg',
        'pdf': 'downloads_pdf',
        'svg': 'downloads_svg',
    }
    dl_field = field_map.get(fmt, 'downloads_png')
    setattr(analytics, dl_field, F(dl_field) + 1)
    analytics.save(update_fields=[dl_field])

    return JsonResponse({'status': 'ok'})


@login_required
def user_stats(request):
    from subscription.services import get_upgrade_context
    ctx = get_upgrade_context(request.user)

    total = AIDesign.objects.filter(user=request.user).count()
    favorites = AIDesign.objects.filter(user=request.user, is_favorite=True).count()
    saved = AIDesign.objects.filter(user=request.user, is_saved=True).count()
    total_downloads = AIDesign.objects.filter(user=request.user).aggregate(s=Sum('downloads'))['s'] or 0

    return JsonResponse({
        'total': total,
        'favorites': favorites,
        'saved': saved,
        'total_downloads': total_downloads,
        'today_count': ctx['ai_generations_used_today'],
        'daily_limit': ctx.get('plan', {}).get('max_ai_generations_per_day', 3),
        'remaining': ctx['ai_generations_remaining_today'],
    })
