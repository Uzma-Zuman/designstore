from django.core.management.base import BaseCommand
from subscription.models import UserPlan


class Command(BaseCommand):
    help = 'Reset monthly download counters for all users'

    def handle(self, *args, **options):
        count = UserPlan.objects.exclude(downloads_used=0).update(
            downloads_used=0,
        )
        self.stdout.write(self.style.SUCCESS(f'Reset monthly download limits for {count} users'))
