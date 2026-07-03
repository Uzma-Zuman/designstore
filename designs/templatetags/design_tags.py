from django import template
from designs.models import Category, SubCategory

register = template.Library()


@register.simple_tag
def get_nav_categories():
    categories = Category.objects.filter(
        is_active=True,
        slug__in=['figma', 'ai']
    ).prefetch_related(
        'subcategories'
    ).order_by('display_order')
    result = []
    for cat in categories:
        subs = cat.subcategories.filter(is_active=True).order_by('display_order')
        result.append({
            'category': cat,
            'subcategories': subs,
        })
    return result
