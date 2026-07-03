import os, re, sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'designstore.settings')
import django
django.setup()

from django.urls import reverse, NoReverseMatch, get_resolver

print('=' * 60)
print('STEP 1: Testing ALL named URLs')
print('=' * 60)

# Collect all URL names from every app
all_url_names = set()
resolver = get_resolver()
for key in resolver.reverse_dict.keys():
    if isinstance(key, str):
        all_url_names.add(key)

# Test each URL name
bad_urls = []
for name in sorted(all_url_names):
    try:
        url = reverse(name)
        print(f'  OK: {name}')
    except NoReverseMatch:
        bad_urls.append(name)
    except Exception as e:
        bad_urls.append(f'{name} ({e})')

if bad_urls:
    print(f'\n  FAILED ({len(bad_urls)}):')
    for b in bad_urls:
        print(f'    {b}')

print(f'\nTotal URL names: {len(all_url_names)}, Bad: {len(bad_urls)}')

print('\n' + '=' * 60)
print('STEP 2: Scanning templates for missing URL reversals')
print('=' * 60)

templates_dir = 'templates'
template_url_refs = []
for root, dirs, files in os.walk(templates_dir):
    for f in files:
        if f.endswith('.html'):
            path = os.path.join(root, f)
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                content = fh.read()
            urls = re.findall(r"url\s+['\"]([\w:]+)['\"]", content)
            urls += re.findall(r"url\s*\(\s*['\"]([\w:]+)['\"]\s*\)", content)
            for u in urls:
                if ':' in u and not u.startswith('http'):
                    template_url_refs.append((path, u))

# Test each URL reference
for path, url_ref in template_url_refs:
    try:
        reverse(url_ref)
    except NoReverseMatch:
        print(f'  BROKEN: {path}: {url_ref}')

print('Template URL scan complete')

print('\n' + '=' * 60)
print('STEP 3: Checking template syntax and extends')
print('=' * 60)

for root, dirs, files in os.walk(templates_dir):
    for f in files:
        if f.endswith('.html'):
            path = os.path.join(root, f)
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                content = fh.read()
            extends = re.findall(r"{%\s*extends\s+['\"](.+)['\"]\s*%}", content)
            for ext in extends:
                ext_path = os.path.join(templates_dir, ext.replace("'", "").replace('"', ''))
                if not os.path.exists(ext_path):
                    # Maybe it's an app template
                    app_template = ext.split('/')
                    if len(app_template) > 1:
                        app_dir = f'subscription/templates/{ext}'
                        if not os.path.exists(app_dir):
                            print(f'  MISSING EXTENDS: {path} -> {ext}')
                else:
                    pass  # Found

print('Template extends check complete')

print('\n' + '=' * 60)
print('STEP 4: Checking all imports in Python files')
print('=' * 60)

# Test that all view modules can be imported
apps = ['core', 'accounts', 'designs', 'blog', 'checkout', 'ai_generator', 'dashboard', 'subscription', 'seo']
for app in apps:
    try:
        __import__(f'{app}.views')
        print(f'  OK: {app}.views')
    except Exception as e:
        print(f'  FAIL: {app}.views -> {e}')
    try:
        __import__(f'{app}.urls')
        print(f'  OK: {app}.urls')
    except Exception as e:
        print(f'  FAIL: {app}.urls -> {e}')
    try:
        __import__(f'{app}.admin')
        print(f'  OK: {app}.admin')
    except Exception as e:
        print(f'  FAIL: {app}.admin -> {e}')

print('\nAll checks complete')
