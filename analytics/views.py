from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from analytics.models import ClickAnalytics, SearchAnalytics
import json


@require_POST
@csrf_exempt
def track_click(request):
    try:
        data = json.loads(request.body)
        ClickAnalytics.objects.create(
            element=data.get('element', ''),
            page=data.get('page', ''),
            user=request.user if request.user.is_authenticated else None,
            session_key=request.session.session_key or '',
        )
        return JsonResponse({'status': 'ok'})
    except Exception:
        return JsonResponse({'status': 'error'}, status=400)


@require_POST
@csrf_exempt
def track_search(request):
    try:
        data = json.loads(request.body)
        keyword = data.get('keyword', '').strip()
        if keyword and len(keyword) >= 2:
            SearchAnalytics.objects.create(
                keyword=keyword,
                result_count=data.get('result_count', 0),
                is_no_result=data.get('result_count', 0) == 0,
                user=request.user if request.user.is_authenticated else None,
                ip_address=request.META.get('REMOTE_ADDR', ''),
                session_key=request.session.session_key or '',
            )
        return JsonResponse({'status': 'ok'})
    except Exception:
        return JsonResponse({'status': 'error'}, status=400)
