"""Management command to seed the database with default data."""
from django.core.management.base import BaseCommand
from bot.utils.database import init_db


class Command(BaseCommand):
    help = 'Seed database with default AI providers, models, and genres'

    def handle(self, *args, **options):
        init_db()
        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))
