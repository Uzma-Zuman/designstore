from django.core.management.base import BaseCommand
from designs.models import Category, SubCategory


class Command(BaseCommand):
    help = 'Create Figma and AI categories with subcategories'

    def handle(self, *args, **options):
        figma, _ = Category.objects.update_or_create(
            slug='figma',
            defaults={
                'name': 'Figma',
                'description': 'Premium Figma UI kits, design systems, components, and templates for web, mobile, and desktop interfaces. Fully editable with Auto Layout and global styles.',
                'icon': 'ri-pencil-ruler-2-line',
                'is_active': True,
                'is_featured': True,
                'is_trending': True,
                'show_on_homepage': True,
                'display_order': 1,
                'seo_title': 'Figma UI Kits & Templates | DesignStore',
                'seo_description': 'Download premium Figma UI kits, dashboards, landing pages, mobile UI templates, and design systems. Fully editable with Auto Layout and global styles.',
                'seo_keywords': 'figma ui kits, figma templates, figma dashboards, figma landing pages, figma components, figma design systems',
            }
        )

        ai, _ = Category.objects.update_or_create(
            slug='ai',
            defaults={
                'name': 'AI',
                'description': 'AI-powered design resources, dashboards, landing pages, chatbot interfaces, and UI kits for modern AI and SaaS applications.',
                'icon': 'ri-ai-generate',
                'is_active': True,
                'is_featured': True,
                'is_trending': True,
                'show_on_homepage': True,
                'display_order': 2,
                'seo_title': 'AI Design Resources & Templates | DesignStore',
                'seo_description': 'Download AI design resources, AI dashboards, chatbot UI templates, AI landing pages, and AI SaaS interfaces for modern applications.',
                'seo_keywords': 'ai design resources, ai dashboards, ai landing pages, ai chatbot ui, ai ui kits, ai components, ai templates',
            }
        )

        figma_subs = [
            {'name': 'SaaS Dashboard', 'slug': 'figma-saas-dashboard', 'order': 1, 'desc': 'SaaS dashboard UI kits and admin panel templates for web applications.'},
            {'name': 'Mobile UI', 'slug': 'figma-mobile-ui', 'order': 2, 'desc': 'Mobile app UI kits for iOS and Android with modern design patterns.'},
            {'name': 'Landing Pages', 'slug': 'figma-landing-pages', 'order': 3, 'desc': 'Conversion-optimized landing page templates for startups and businesses.'},
            {'name': 'UI Kits', 'slug': 'figma-ui-kits', 'order': 4, 'desc': 'Comprehensive UI kits with buttons, forms, cards, and design system components.'},
            {'name': 'Components', 'slug': 'figma-components', 'order': 5, 'desc': 'Reusable UI components and widgets for rapid prototyping and development.'},
            {'name': 'Website UI', 'slug': 'figma-website-ui', 'order': 6, 'desc': 'Complete website UI templates including homepage, about, pricing, and contact pages.'},
            {'name': 'Dashboards', 'slug': 'figma-dashboards', 'order': 7, 'desc': 'Analytics, finance, project management, and admin dashboard templates.'},
        ]

        ai_subs = [
            {'name': 'AI Dashboards', 'slug': 'ai-dashboards', 'order': 1, 'desc': 'AI-powered analytics dashboards and monitoring interfaces for ML models.'},
            {'name': 'AI Landing Pages', 'slug': 'ai-landing-pages', 'order': 2, 'desc': 'High-converting landing pages for AI products, startups, and SaaS platforms.'},
            {'name': 'AI Chatbots', 'slug': 'ai-chatbots', 'order': 3, 'desc': 'Chatbot and conversational AI UI templates with modern messaging interfaces.'},
            {'name': 'AI UI Kits', 'slug': 'ai-ui-kits', 'order': 4, 'desc': 'Complete AI design system UI kits with components tailored for AI applications.'},
            {'name': 'AI Components', 'slug': 'ai-components', 'order': 5, 'desc': 'Reusable AI UI components including chat bubbles, input fields, and status indicators.'},
            {'name': 'AI Templates', 'slug': 'ai-templates', 'order': 6, 'desc': 'Full-page AI application templates for various AI use cases and industries.'},
        ]

        all_subs = figma_subs + ai_subs

        cat_created = 0
        sub_created = 0

        for item in all_subs:
            _, was_created = Category.objects.update_or_create(
                slug=item['slug'],
                defaults={
                    'name': item['name'],
                    'description': item['desc'],
                    'icon': 'ri-folder-5-line',
                    'is_active': True,
                    'is_featured': True,
                    'show_on_homepage': True,
                    'display_order': item['order'],
                }
            )
            if was_created:
                cat_created += 1

            parent_cat = figma if item in figma_subs else ai
            _, sub_created_flag = SubCategory.objects.update_or_create(
                slug=item['slug'],
                defaults={
                    'name': item['name'],
                    'category': parent_cat,
                    'description': item['desc'],
                    'display_order': item['order'],
                    'is_active': True,
                }
            )
            if sub_created_flag:
                sub_created += 1

        self.stdout.write(self.style.SUCCESS(f'Categories: Figma and AI created/updated'))
        self.stdout.write(self.style.SUCCESS(f'Sub-category Categories: {cat_created} created'))
        self.stdout.write(self.style.SUCCESS(f'SubCategory records: {sub_created} created'))
