import threading
from django.utils import timezone
from django.db.models import F as Increment
from .models import VisitorAnalytics, PageAnalytics


class VisitorTrackingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self._active = threading.local()

    def __call__(self, request):
        self.process_request(request)
        response = self.get_response(request)
        self.process_response(request, response)
        return response

    def process_request(self, request):
        if request.path.startswith('/static/') or request.path.startswith('/media/'):
            return
        if request.path.startswith('/admin/') or request.path.startswith('/admin-dashboard/'):
            return

        session_key = request.session.session_key
        if not session_key:
            request.session.save()
            session_key = request.session.session_key

        ip = self.get_client_ip(request) or ''
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        referer = request.META.get('HTTP_REFERER', '')

        is_authenticated = request.user.is_authenticated
        user = request.user if is_authenticated else None

        visitor, created = VisitorAnalytics.objects.get_or_create(
            session_key=session_key,
            defaults={
                'user': user,
                'ip_address': ip,
                'device_type': self.get_device_type(user_agent),
                'browser': self.get_browser(user_agent),
                'os': self.get_os(user_agent),
                'referral_source': self.get_referral_source(referer),
                'referral_url': referer,
                'landing_page': request.path,
                'is_authenticated': is_authenticated,
            }
        )

        if not created:
            fields_to_update = ['pages_visited']
            if visitor.user != user:
                visitor.user = user
                visitor.is_authenticated = is_authenticated
                fields_to_update.extend(['user', 'is_authenticated'])
            if not visitor.is_returning:
                visitor.is_returning = True
                fields_to_update.append('is_returning')
            visitor.pages_visited = Increment('pages_visited') + 1
            visitor.save(update_fields=fields_to_update)
            visitor.refresh_from_db(fields=fields_to_update)

        request.visitor = visitor
        self._active.visitor = visitor

    def process_response(self, request, response):
        if hasattr(request, 'visitor') and request.visitor:
            visitor = request.visitor
            visitor.exit_page = request.path
            visitor.save(update_fields=['exit_page'])

            if not request.path.startswith('/static/') and not request.path.startswith('/media/'):
                page_url = request.path
                from django.db.utils import IntegrityError
                try:
                    PageAnalytics.objects.create(
                        page_url=page_url,
                        date=timezone.now().date(),
                    )
                except IntegrityError:
                    pass
                PageAnalytics.objects.filter(page_url=page_url, date=timezone.now().date()).update(
                    views=Increment('views') + 1
                )

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR', '')

    def get_device_type(self, ua):
        ua_lower = ua.lower()
        if 'mobile' in ua_lower or 'android' in ua_lower or 'iphone' in ua_lower:
            return 'mobile'
        if 'tablet' in ua_lower or 'ipad' in ua_lower:
            return 'tablet'
        return 'desktop'

    def get_browser(self, ua):
        if 'Chrome' in ua and 'Edg' not in ua:
            return 'Chrome'
        if 'Firefox' in ua:
            return 'Firefox'
        if 'Safari' in ua and 'Chrome' not in ua:
            return 'Safari'
        if 'Edg' in ua:
            return 'Edge'
        if 'OPR' in ua or 'Opera' in ua:
            return 'Opera'
        return 'Unknown'

    def get_os(self, ua):
        if 'Windows' in ua:
            return 'Windows'
        if 'Mac OS' in ua or 'macOS' in ua:
            return 'macOS'
        if 'Linux' in ua:
            return 'Linux'
        if 'Android' in ua:
            return 'Android'
        if 'iOS' in ua or 'iPhone' in ua or 'iPad' in ua:
            return 'iOS'
        return 'Unknown'

    def get_referral_source(self, referer):
        if not referer:
            return 'direct'
        if 'google.' in referer:
            return 'google'
        if 'facebook.' in referer or 'fb.' in referer:
            return 'facebook'
        if 'instagram.' in referer:
            return 'instagram'
        if 'linkedin.' in referer:
            return 'linkedin'
        if 'twitter.' in referer or 'x.com' in referer:
            return 'twitter'
        if 'pinterest.' in referer:
            return 'pinterest'
        if 'behance.' in referer:
            return 'behance'
        if 'dribbble.' in referer:
            return 'dribbble'
        return 'other'
