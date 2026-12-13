#!/usr/bin/env python
"""Management command to create default AI provider entries."""
from django.core.management.base import BaseCommand
from bot.utils.database import _create_default_providers


class Command(BaseCommand):
    help = 'Create default AI provider and model entries'

    def handle(self, *args, **options):
        _create_default_providers()
        self.stdout.write(self.style.SUCCESS('Default AI providers created!'))
