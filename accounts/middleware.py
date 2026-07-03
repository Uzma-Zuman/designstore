from django.shortcuts import redirect
from django.urls import reverse
from django.conf import settings


class StaffRequiredMiddleware:
    """Protect admin URLs from non-staff users.

    Intercepts requests to /admin/, /admin-dashboard/, and /dashboard/admin/
    and verifies the user has staff or superuser privileges.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path_info

        admin_prefixes = (
            settings.ADMIN_URL_PREFIX,
            '/admin-dashboard/',
            '/dashboard/admin/',
        )

        exclude_paths = (
            '/admin/login/',
            '/admin/logout/',
            '/admin/password_reset/',
        )

        if any(path.startswith(p) for p in admin_prefixes):
            if any(path.startswith(e) for e in exclude_paths):
                return self.get_response(request)

            if not request.user.is_authenticated:
                return redirect('admin:login')

            if not request.user.is_staff and not request.user.is_superuser:
                return redirect('accounts:access_denied')

        return self.get_response(request)
