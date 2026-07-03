from django.contrib.admin import AdminSite as DjangoAdminSite
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.translation import gettext_lazy as _


class AdminSite(DjangoAdminSite):
    site_header = _('DesignStore Administration')
    site_title = _('DesignStore Admin')
    index_title = _('Dashboard')

    login_template = 'admin/login.html'

    def has_permission(self, request):
        return request.user.is_active and (request.user.is_staff or request.user.is_superuser)

    def login(self, request, extra_context=None):
        if request.method == 'POST':
            username = request.POST.get('username')
            password = request.POST.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                if user.is_staff or user.is_superuser:
                    login(request, user)
                    messages.success(request, f'Welcome back, {user.username}!')
                    return redirect(self.get_admin_dashboard_url())
                else:
                    messages.error(request, 'You do not have administrator privileges.')
                    return redirect('accounts:access_denied')
            else:
                messages.error(request, 'Invalid username or password.')
                return redirect('admin:login')

        if request.user.is_authenticated:
            if not request.user.is_staff and not request.user.is_superuser:
                return redirect('accounts:access_denied')

        return super().login(request, extra_context)

    def get_admin_dashboard_url(self):
        return reverse('dashboard:index')


admin_site = AdminSite()
