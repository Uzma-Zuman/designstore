from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.inclusion_tag('seo/meta_tags.html', takes_context=True)
def seo_meta(context):
    """
    Render all SEO meta tags from a 'seo' dict or individual block variables.
    Expects context to have: seo_title, seo_description, seo_keywords,
    og_title, og_description, og_image, og_type,
    twitter_title, twitter_description, twitter_image,
    robots_index, robots_follow, canonical_url
    """
    seo = context.get('seo', {})
    request = context.get('request')

    title = seo.get('title') or context.get('seo_title') or ''
    description = seo.get('description') or context.get('seo_description') or ''
    keywords = seo.get('keywords') or context.get('seo_keywords') or ''
    og_title = seo.get('og_title') or context.get('og_title') or title
    og_description = seo.get('og_description') or context.get('og_description') or description
    og_type = seo.get('og_type') or context.get('og_type') or 'website'
    twitter_title = seo.get('twitter_title') or context.get('twitter_title') or title
    twitter_description = seo.get('twitter_description') or context.get('twitter_description') or description
    robots_index = seo.get('robots_index', context.get('robots_index', True))
    robots_follow = seo.get('robots_follow', context.get('robots_follow', True))

    og_image = seo.get('og_image') or context.get('og_image') or ''
    twitter_image = seo.get('twitter_image') or context.get('twitter_image') or og_image
    canonical = seo.get('canonical_url') or context.get('canonical_url') or ''

    if request and og_image and not og_image.startswith('http'):
        og_image = request.build_absolute_uri(og_image)
    if request and twitter_image and not twitter_image.startswith('http'):
        twitter_image = request.build_absolute_uri(twitter_image)
    if request and canonical:
        if not canonical.startswith('http'):
            canonical = request.build_absolute_uri(canonical)

    return {
        'title': title,
        'description': description,
        'keywords': keywords,
        'og_title': og_title,
        'og_description': og_description,
        'og_image': og_image,
        'og_type': og_type,
        'twitter_title': twitter_title,
        'twitter_description': twitter_description,
        'twitter_image': twitter_image,
        'robots_index': str(robots_index).lower(),
        'robots_follow': str(robots_follow).lower(),
        'canonical': canonical,
    }
