from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from django.contrib.auth.models import User
from .models import Subscription, DownloadHistory


@receiver(post_save, sender=Subscription)
def handle_subscription_post_save(sender, instance, created, **kwargs):
    from accounts.models import Profile, Notification
    profile, _ = Profile.objects.get_or_create(user=instance.user)

    if instance.status == 'active':
        profile.is_premium = True
        profile.save(update_fields=['is_premium'])
        if created:
            Notification.objects.create(
                user=instance.user,
                type='subscription',
                message=f'Welcome to Premium! Your {instance.plan.name} plan is active.',
                link='/accounts/subscription/'
            )
    elif instance.status in ('expired', 'cancelled'):
        other_active = Subscription.objects.filter(
            user=instance.user, status='active'
        ).exclude(id=instance.id).exists()
        if not other_active:
            profile.is_premium = False
            profile.save(update_fields=['is_premium'])
        if instance.status == 'expired':
            Notification.objects.create(
                user=instance.user,
                type='subscription',
                message='Your Premium subscription has expired. Renew to keep downloading.',
                link='/accounts/subscription/'
            )


@receiver(post_save, sender=DownloadHistory)
def handle_download_post_save(sender, instance, created, **kwargs):
    if created:
        from analytics.models import DesignAnalytics
        from django.db.models import F
        da, _ = DesignAnalytics.objects.get_or_create(design=instance.design)
        DesignAnalytics.objects.filter(id=da.id).update(
            total_downloads=F('total_downloads') + 1,
            last_download=timezone.now(),
        )
