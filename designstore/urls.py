from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap
from django.views.generic import TemplateView
from .sitemaps import sitemaps
from accounts.admin_site import admin_site

urlpatterns = [
    path('admin/', admin_site.urls),
    path('', include('core.urls')),
    path('accounts/', include('accounts.urls')),
    path('designs/', include('designs.urls')),
    path('orders/', include('custom_orders.urls')),
    path('blog/', include('blog.urls')),
    path('admin-dashboard/', include('dashboard.urls')),
    path('ai-generator/', include('ai_generator.urls')),
    path('subscription/', include('subscription.urls')),

    path('checkout/', include('checkout.urls')),
    path('cart/', include('checkout.cart_urls')),

    # SEO
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='sitemap'),
    path('robots.txt', TemplateView.as_view(template_name='robots.txt', content_type='text/plain'), name='robots'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
