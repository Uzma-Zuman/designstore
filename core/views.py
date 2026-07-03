from django.shortcuts import render
from django.db.models import Count, Q, Sum

def home(request):
    from designs.models import Category, Design, SubCategory
    from django.db.models import Count, Q

    figma_cat = Category.objects.filter(slug='figma', is_active=True).first()
    ai_cat = Category.objects.filter(slug='ai', is_active=True).first()

    figma_sub_slugs = ['figma-saas-dashboard', 'figma-mobile-ui', 'figma-landing-pages', 'figma-ui-kits', 'figma-components', 'figma-website-ui', 'figma-dashboards']
    ai_sub_slugs = ['ai-dashboards', 'ai-landing-pages', 'ai-chatbots', 'ai-ui-kits', 'ai-components', 'ai-templates']

    figma_sub_cats = Category.objects.filter(slug__in=figma_sub_slugs, is_active=True).annotate(
        total_count=Count('designs', filter=Q(designs__is_active=True)),
    ).order_by('display_order')

    ai_sub_cats = Category.objects.filter(slug__in=ai_sub_slugs, is_active=True).annotate(
        total_count=Count('designs', filter=Q(designs__is_active=True)),
    ).order_by('display_order')

    featured = Design.objects.filter(is_active=True, is_featured=True).order_by('-rating_avg')[:8]
    trending = Design.objects.filter(is_active=True, is_trending=True).order_by('-downloads')[:8]
    recent = Design.objects.filter(is_active=True).order_by('-created_at')[:8]

    faq_items = [
        {'q': 'Are all templates editable?', 'a': 'Yes, every Figma resource is fully editable and organized with Auto Layout, components and global styles. You can customize colors, typography and layouts effortlessly.'},
        {'q': 'Can I use designs commercially?', 'a': 'Yes. Premium license allows commercial usage including client projects, SaaS products and startup interfaces. Free designs have attribution requirements.'},
        {'q': 'Do you provide updates?', 'a': 'Yes, every purchased template receives free lifetime updates. We continuously improve our resources with new screens, components and design improvements.'},
        {'q': 'Can I request custom UI design?', 'a': 'Absolutely. We offer custom UI/UX design services for startups and businesses. Submit your requirements and our team will provide a quote within 48 hours.'},
    ]
    ctx = {
        'faq_items': faq_items,
        'figma_cat': figma_cat,
        'ai_cat': ai_cat,
        'figma_sub_cats': figma_sub_cats,
        'ai_sub_cats': ai_sub_cats,
        'featured': featured,
        'trending': trending,
        'recent': recent,
    }
    return render(request, 'core/home.html', ctx)

def about(request):
    return render(request, 'core/about.html')

def pricing(request):
    from subscription.models import Plan
    plans = Plan.objects.filter(is_active=True, is_public=True).order_by('sort_order')
    faq_items = [
        {'q': 'Can I switch plans anytime?', 'a': 'Yes, you can upgrade, downgrade or cancel your subscription at any time. When upgrading, you get immediate access to all new features. Downgrades take effect at the end of your billing period.'},
        {'q': 'Can I use designs commercially?', 'a': 'Yes. Premium and Pro plans include full commercial usage rights, allowing you to use designs in client projects, SaaS products and commercial applications. The Free plan has limited usage terms.'},
        {'q': 'What file formats are available?', 'a': 'Free plan includes PNG export only. Premium plan adds SVG, PDF, JPG, ZIP, Figma, and AI formats. Pro plan unlocks all formats including PSD, Sketch, and XD.'},
        {'q': 'How do AI generation limits work?', 'a': 'Free users get 5 AI generations per day with 1 regeneration per design. Premium users get 300 per month with unlimited regenerations. Pro users have unlimited generations.'},
        {'q': 'Is there a free trial for Premium?', 'a': 'We offer a 14-day money-back guarantee on all paid plans. Start with Free and upgrade anytime — no commitment required.'},
    ]
    return render(request, 'core/pricing.html', {'plans': plans, 'faq_items': faq_items})

def contact(request):
    return render(request, 'core/contact.html')

def custom_design(request):
    return render(request, 'core/custom_design.html')

def privacy(request):
    return render(request, 'core/privacy.html')

def terms(request):
    return render(request, 'core/terms.html')

def categories_view(request):
    from designs.models import Category, Design, SubCategory

    categories = Category.objects.filter(is_active=True).annotate(
        total_count=Count('designs', filter=Q(designs__is_active=True)),
        free_count=Count('designs', filter=Q(designs__is_active=True, designs__type='free')),
        premium_count=Count('designs', filter=Q(designs__is_active=True, designs__type='premium')),
    ).order_by('name')

    popular = categories.order_by('-total_count')[:10]

    figma_cat = Category.objects.filter(slug='figma', is_active=True).first()
    ai_cat = Category.objects.filter(slug='ai', is_active=True).first()

    figma_subs = []
    ai_subs = []
    if figma_cat:
        figma_subs = SubCategory.objects.filter(category=figma_cat, is_active=True).order_by('display_order')
    if ai_cat:
        ai_subs = SubCategory.objects.filter(category=ai_cat, is_active=True).order_by('display_order')

    total_categories = categories.count()
    total_designs = Design.objects.filter(is_active=True).count()
    total_downloads = Design.objects.filter(is_active=True).aggregate(s=Sum('downloads'))['s'] or 0
    total_premium = Design.objects.filter(is_active=True, type='premium').count()
    total_designers = 8000

    industries = [
        {'name': 'Startup', 'icon': 'ri-rocket-line', 'color': '#3B82F6', 'cats': 'SaaS, Landing Pages'},
        {'name': 'Finance', 'icon': 'ri-bank-line', 'color': '#10B981', 'cats': 'Finance, Banking, Crypto'},
        {'name': 'Healthcare', 'icon': 'ri-heart-pulse-line', 'color': '#EF4444', 'cats': 'Health, Medical, Wellness'},
        {'name': 'Education', 'icon': 'ri-graduation-cap-line', 'color': '#8B5CF6', 'cats': 'Edu, Learning, Courses'},
        {'name': 'Travel', 'icon': 'ri-flight-takeoff-line', 'color': '#F59E0B', 'cats': 'Travel, Hospitality'},
        {'name': 'Real Estate', 'icon': 'ri-building-line', 'color': '#EC4899', 'cats': 'Property, Rent, Buy'},
        {'name': 'Food', 'icon': 'ri-restaurant-line', 'color': '#F97316', 'cats': 'Food, Restaurant, Delivery'},
        {'name': 'Fitness', 'icon': 'ri-run-line', 'color': '#22D3EE', 'cats': 'Fitness, Health, Sport'},
        {'name': 'Crypto', 'icon': 'ri-coin-line', 'color': '#FBBF24', 'cats': 'Crypto, Web3, Blockchain'},
        {'name': 'AI', 'icon': 'ri-ai-generate', 'color': '#A855F7', 'cats': 'AI, ML, Chat, Automation'},
    ]

    platforms = [
        {'name': 'Web', 'icon': 'ri-global-line', 'desc': 'Responsive websites & web apps'},
        {'name': 'Mobile', 'icon': 'ri-smartphone-line', 'desc': 'iOS & Android native interfaces'},
        {'name': 'Desktop', 'icon': 'ri-monitor-line', 'desc': 'Desktop app UI & admin panels'},
        {'name': 'Tablet', 'icon': 'ri-tablet-line', 'desc': 'Tablet-optimized layouts'},
        {'name': 'Watch', 'icon': 'ri-watch-line', 'desc': 'Wearable & watch interfaces'},
        {'name': 'Cross Platform', 'icon': 'ri-apps-2-line', 'desc': 'Multi-platform design systems'},
    ]

    software = [
        {'name': 'Figma', 'icon': 'ri-pencil-ruler-2-line', 'count': '2,400+'},
        {'name': 'AI', 'icon': 'ri-ai-generate', 'count': '800+'},
    ]

    styles = [
        {'name': 'Minimal', 'icon': 'ri-emotion-line', 'desc': 'Clean, simple, focused'},
        {'name': 'Modern', 'icon': 'ri-sparkling-line', 'desc': 'Contemporary design trends'},
        {'name': 'Dark', 'icon': 'ri-moon-line', 'desc': 'Dark theme interfaces'},
        {'name': 'Glassmorphism', 'icon': 'ri-blur-off-line', 'desc': 'Frosted glass aesthetics'},
        {'name': 'Neumorphism', 'icon': 'ri-shape-line', 'desc': 'Soft UI depth'},
        {'name': 'Corporate', 'icon': 'ri-building-2-line', 'desc': 'Business & enterprise'},
        {'name': 'Creative', 'icon': 'ri-palette-line', 'desc': 'Artistic & unique'},
        {'name': 'Luxury', 'icon': 'ri-gemini-line', 'desc': 'High-end premium feel'},
        {'name': 'Gradient', 'icon': 'ri-gradienter-line', 'desc': 'Color gradient interfaces'},
    ]

    collections = [
        {'name': 'Premium Figma Kits', 'icon': 'ri-pencil-ruler-2-line', 'count': '156 Kits', 'color': 'gold'},
        {'name': 'AI Design Resources', 'icon': 'ri-ai-generate', 'count': '64 Resources', 'color': 'purple'},
        {'name': 'Top Dashboards', 'icon': 'ri-dashboard-line', 'count': '64 Templates', 'color': 'blue'},
        {'name': 'Landing Pages', 'icon': 'ri-global-line', 'count': '56 Pages', 'color': 'green'},
        {'name': 'Mobile UI Kits', 'icon': 'ri-smartphone-line', 'count': '72 Apps', 'color': 'purple'},
        {'name': 'SaaS Templates', 'icon': 'ri-cloud-line', 'count': '48 Kits', 'color': 'gold'},
        {'name': 'Premium Only', 'icon': 'ri-vip-crown-line', 'count': '156 Items', 'color': 'gold'},
        {'name': 'Free Starter Kits', 'icon': 'ri-gift-line', 'count': '42 Items', 'color': 'green'},
    ]

    ctx = {
        'categories': categories,
        'popular': popular,
        'figma_cat': figma_cat,
        'ai_cat': ai_cat,
        'figma_subs': figma_subs,
        'ai_subs': ai_subs,
        'industries': industries,
        'platforms': platforms,
        'software': software,
        'styles': styles,
        'collections': collections,
        'total_categories': total_categories,
        'total_designs': total_designs,
        'total_downloads': total_downloads,
        'total_premium': total_premium,
        'total_designers': total_designers,
    }
    return render(request, 'core/categories.html', ctx)