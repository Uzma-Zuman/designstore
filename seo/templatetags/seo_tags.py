import json
from django import template
from django.utils.safestring import mark_safe
from django.urls import reverse

register = template.Library()


@register.inclusion_tag('seo/breadcrumbs.html', takes_context=True)
def breadcrumbs(context, items=None):
    """
    Render breadcrumbs with JSON-LD.
    items is a list of dicts: [{'title': 'Home', 'url': '/'}, ...]
    If items is None, tries to build from context['breadcrumbs'].
    """
    crumbs = items if items is not None else context.get('breadcrumbs', [])
    if not crumbs and 'request' in context:
        crumbs = [{'title': 'Home', 'url': reverse('core:home')}]
    return {'breadcrumbs': crumbs, 'request': context.get('request')}


@register.simple_tag(takes_context=True)
def json_ld_organization(context):
    data = {
        '@context': 'https://schema.org',
        '@type': 'Organization',
        'name': 'DesignStore',
        'url': context['request'].build_absolute_uri('/'),
        'logo': context['request'].scheme + '://' + context['request'].get_host() + '/static/images/favicon.png',
        'description': 'Premium marketplace for Figma UI kits and AI design resources.',
        'sameAs': [
            'https://twitter.com/designstore',
            'https://facebook.com/designstore',
            'https://dribbble.com/designstore',
            'https://behance.net/designstore',
        ],
    }
    return mark_safe(f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>')


@register.simple_tag(takes_context=True)
def json_ld_website(context):
    data = {
        '@context': 'https://schema.org',
        '@type': 'WebSite',
        'name': 'DesignStore',
        'url': context['request'].build_absolute_uri('/'),
        'description': 'Premium marketplace for Figma UI kits, AI design resources, templates, components, and design systems.',
        'potentialAction': {
            '@type': 'SearchAction',
            'target': {
                '@type': 'EntryPoint',
                'urlTemplate': context['request'].build_absolute_uri('/designs/search/?q={search_term_string}'),
            },
            'query-input': 'required name=search_term_string',
        },
    }
    return mark_safe(f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>')


@register.simple_tag(takes_context=True)
def json_ld_breadcrumbs(context, items):
    data = {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {
                '@type': 'ListItem',
                'position': i + 1,
                'name': item.get('title', ''),
                'item': context['request'].build_absolute_uri(item.get('url', '/')),
            }
            for i, item in enumerate(items)
        ],
    }
    return mark_safe(f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>')


@register.simple_tag(takes_context=True)
def json_ld_product(context, design, avg_rating=None, review_count=None):
    request = context['request']
    image_url = ''
    if design.preview_image:
        image_url = request.build_absolute_uri(design.preview_image.url)
    elif design.thumbnail:
        image_url = request.build_absolute_uri(design.thumbnail.url)
    else:
        image_url = request.build_absolute_uri('/static/images/og-image.jpg')

    data = {
        '@context': 'https://schema.org',
        '@type': 'Product',
        '@id': request.build_absolute_uri(),
        'name': design.title,
        'description': (design.short_description or design.description)[:500],
        'url': request.build_absolute_uri(),
        'image': image_url,
        'category': design.category.name if design.category else 'Design',
        'brand': {'@type': 'Brand', 'name': 'DesignStore'},
        'offers': {
            '@type': 'Offer',
            'price': str(design.price),
            'priceCurrency': 'USD',
            'availability': 'https://schema.org/InStock',
        },
    }
    if avg_rating is not None and review_count and review_count > 0:
        data['aggregateRating'] = {
            '@type': 'AggregateRating',
            'ratingValue': f'{avg_rating:.1f}',
            'reviewCount': str(review_count),
        }
    return mark_safe(f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>')


@register.simple_tag(takes_context=True)
def json_ld_article(context, blog):
    request = context['request']
    image_url = ''
    if blog.featured_image:
        image_url = request.build_absolute_uri(blog.featured_image.url)
    else:
        image_url = request.build_absolute_uri('/static/images/og-image.jpg')

    data = {
        '@context': 'https://schema.org',
        '@type': 'Article',
        '@id': request.build_absolute_uri(),
        'headline': blog.title,
        'description': (blog.excerpt or blog.content)[:500],
        'url': request.build_absolute_uri(),
        'mainEntityOfPage': request.build_absolute_uri(),
        'image': image_url,
        'author': {
            '@type': 'Person',
            'name': blog.author.get_full_name() or blog.author.username,
        },
        'publisher': {
            '@type': 'Organization',
            'name': 'DesignStore',
            'logo': {
                '@type': 'ImageObject',
                'url': request.build_absolute_uri('/static/images/favicon.png'),
            },
        },
        'datePublished': blog.published_at.isoformat() if blog.published_at else blog.created_at.isoformat(),
        'dateModified': blog.updated_at.isoformat(),
    }
    return mark_safe(f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>')


@register.simple_tag(takes_context=True)
def json_ld_faq(context, faq_items):
    data = {
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [
            {
                '@type': 'Question',
                'name': item.get('q', ''),
                'acceptedAnswer': {
                    '@type': 'Answer',
                    'text': item.get('a', ''),
                },
            }
            for item in faq_items
        ],
    }
    return mark_safe(f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>')


@register.simple_tag(takes_context=True)
def json_ld_collection_page(context, items, name='Design Collection', description=''):
    request = context['request']
    data = {
        '@context': 'https://schema.org',
        '@type': 'CollectionPage',
        'name': name,
        'description': description,
        'url': request.build_absolute_uri(),
        'mainEntity': {
            '@type': 'ItemList',
            'itemListElement': [
                {
                    '@type': 'ListItem',
                    'position': i + 1,
                    'item': {
                        '@type': 'Product',
                        'name': item.get('title', item.get('name', '')),
                        'url': request.build_absolute_uri(item.get('url', '/')),
                    },
                }
                for i, item in enumerate(items[:50])
            ],
        },
    }
    return mark_safe(f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>')


@register.simple_tag(takes_context=True)
def canonical_url(context):
    request = context.get('request')
    if not request:
        return ''
    return mark_safe(f'<link rel="canonical" href="{request.build_absolute_uri(request.path)}">')
