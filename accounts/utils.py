import uuid
from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse


def generate_verification_token():
    return uuid.uuid4().hex[:32]


def send_verification_email(request, user):
    token = generate_verification_token()

    # Store token in profile (add field in future, use session for now)
    request.session[f'verify_token_{user.id}'] = token

    verify_url = request.build_absolute_uri(
        reverse('accounts:verify_email', args=[user.id, token])
    )

    send_mail(
        subject='Verify your DesignStore account',
        message=f'''
Hi {user.username},

Thank you for joining DesignStore!

Please verify your email address by clicking the link below:

{verify_url}

If you did not create this account, please ignore this email.

— The DesignStore Team
        ''',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )


def send_password_reset_email(request, user):
    token = generate_verification_token()
    request.session[f'reset_token_{user.id}'] = token

    reset_url = request.build_absolute_uri(
        reverse('accounts:password_reset_confirm', args=[user.id, token])
    )

    send_mail(
        subject='Reset your DesignStore password',
        message=f'''
Hi {user.username},

We received a request to reset your password.

Click the link below to create a new password:

{reset_url}

If you did not request this, please ignore this email.

— The DesignStore Team
        ''',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )
