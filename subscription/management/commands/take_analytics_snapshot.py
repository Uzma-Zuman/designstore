from django.core.management.base import BaseCommand
from subscription.services import take_analytics_snapshot


class Command(BaseCommand):
    help = 'Take a daily analytics snapshot of subscription/download/AI metrics'

    def handle(self, *args, **options):
        snapshot = take_analytics_snapshot()
        self.stdout.write(self.style.SUCCESS(
            f'Analytics snapshot taken: {snapshot.total_downloads} downloads, '
            f'{snapshot.total_ai_generations} AI generations, '
            f'${snapshot.subscription_revenue} revenue'
        ))
