from django.shortcuts import render, redirect
from django.contrib import messages
from .models import CustomOrder
from datetime import date


def create_order(request):
    if request.method == 'POST':
        project_type = request.POST.get('project_type', '')
        budget = request.POST.get('budget', '')
        deadline = request.POST.get('deadline', '')
        description = request.POST.get('description', '')
        contact_email = request.POST.get('contact_email', '')
        contact_phone = request.POST.get('contact_phone', '')
        reference_file = request.FILES.get('reference_file')

        if not all([project_type, budget, deadline, description]):
            messages.error(request, 'Please fill in all required fields.')
            return redirect('core:custom_design')

        if not request.user.is_authenticated and not contact_email:
            messages.error(request, 'Email is required.')
            return redirect('core:custom_design')

        if request.user.is_authenticated and not contact_email:
            contact_email = request.user.email

        try:
            deadline_date = date.fromisoformat(deadline)
        except (ValueError, TypeError):
            messages.error(request, 'Invalid deadline date.')
            return redirect('core:custom_design')

        order = CustomOrder.objects.create(
            user=request.user if request.user.is_authenticated else None,
            project_type=project_type,
            budget=budget,
            deadline=deadline_date,
            description=description,
            reference_file=reference_file,
            contact_email=contact_email,
            contact_phone=contact_phone,
        )

        messages.success(request, 'Your design request has been submitted! We will contact you within 24 hours.')
        return redirect('core:home')

    return redirect('core:custom_design')
