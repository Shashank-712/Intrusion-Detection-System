from django.core.management.base import BaseCommand
from ids_app.sniffer import start_sniffer


class Command(BaseCommand):

    help = 'Starts IDS packet sniffer'

    def handle(self, *args, **kwargs):

        self.stdout.write(
            self.style.SUCCESS(
                'Starting packet sniffer...'
            )
        )

        start_sniffer()