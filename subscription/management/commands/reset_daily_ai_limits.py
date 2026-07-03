from django.core.management.base import BaseCommand
from subscription.models import UserPlan


class Command(BaseCommand):
    help = 'Reset daily AI generation counters for all users'

    def handle(self, *args, **options):
        count = UserPlan.objects.exclude(ai_generations_used_today=0).update(
            ai_generations_used_today=0,
        )
        self.stdout.write(self.style.SUCCESS(f'Reset daily AI limits for {count} users'))
