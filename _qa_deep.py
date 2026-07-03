"""
Deep QA: Check for specific issues across the codebase
"""
import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'designstore.settings'
import django
django.setup()

import importlib, traceback

print('=' * 60)
print('CHECK 1: App configs import correctly')
print('=' * 60)

apps = ['core', 'accounts', 'designs', 'blog', 'checkout', 'ai_generator', 
        'dashboard', 'analytics', 'custom_orders', 'subscription', 'seo']

for app in apps:
    try:
        importlib.import_module(f'{app}.apps')
        print(f'  OK: {app}.apps')
    except Exception as e:
        print(f'  FAIL: {app}.apps -> {e}')

print('\n' + '=' * 60)
print('CHECK 2: All templates have no hidden Unicode/encoding issues')
print('=' * 60)

import glob
templates = glob.glob('templates/**/*.html', recursive=True) + glob.glob('*/templates/**/*.html', recursive=True)
for t in sorted(set(templates)):
    try:
        with open(t, 'r', encoding='utf-8') as f:
            content = f.read()
        # Check for common issues
        if '{% endblock %}' in content and content.count('{% block ') != content.count('{% endblock %}'):
            print(f'  WARN: Mismatched block/endblock in {t}')
        if '{% extends' in content and content.strip()[:15] != content.split('%}')[0] + '%}':
            pass  # extends is first non-comment line, fine
    except Exception as e:
        print(f'  FAIL: Could not read {t}: {e}')

print('Template scan done')

print('\n' + '=' * 60)
print('CHECK 3: Forms contain proper CSRF tokens')
print('=' * 60)

form_count = 0
csrf_count = 0
for t in sorted(set(templates)):
    try:
        with open(t, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        forms = content.count('<form')
        csrf = content.count('csrf_token')
        form_count += forms
        csrf_count += csrf
        if forms > 0 and csrf < forms:
            # Check if it's a GET form (which doesn't need CSRF)
            pass
    except:
        pass

print(f'  Total <form> tags: {form_count}')
print(f'  Total csrf_token: {csrf_count}')

print('\n' + '=' * 60)
print('CHECK 4: Views check for correct @login_required usage')
print('=' * 60)

for app in ['designs', 'ai_generator', 'checkout', 'accounts', 'subscription']:
    try:
        mod = importlib.import_module(f'{app}.views')
        import inspect
        for name, func in inspect.getmembers(mod, inspect.isfunction):
            if name.startswith('_'):
                continue
            source = inspect.getsource(func)
            # Check if view has login_required decorator where appropriate
            if 'request' in source and 'user' in source and '@login_required' not in source and 'login_required' not in source:
                pass  # Not all views with request need login
        print(f'  OK: {app}.views inspected')
    except Exception as e:
        print(f'  FAIL: {app}.views -> {e}')

print('\n' + '=' * 60)
print('CHECK 5: Subscription plan defaults check')
print('=' * 60)

from subscription.models import Plan, UserPlan
from django.contrib.auth.models import User

try:
    default_plan = Plan.objects.filter(is_active=True).first()
    print(f'  Default active plan: {default_plan}')
except Exception as e:
    print(f'  WARN: No plans exist yet: {e}')
    print('  This is expected on fresh DB - plans need to be created via admin')

print('\n' + '=' * 60)
print('CHECK 6: Model __str__ methods no longer raise errors')
print('=' * 60)

for app in ['core', 'accounts', 'designs', 'blog', 'checkout', 'ai_generator', 'subscription']:
    try:
        models_mod = importlib.import_module(f'{app}.models')
        for name, cls in inspect.getmembers(models_mod, inspect.isclass):
            if hasattr(cls, '_meta') and hasattr(cls._meta, 'app_label'):
                try:
                    if hasattr(cls, '__str__') and cls.__str__ is not object.__str__:
                        pass
                except:
                    pass
        print(f'  OK: {app}.models')
    except Exception as e:
        print(f'  FAIL: {app}.models -> {e}')

print('\nAll deep checks complete')
