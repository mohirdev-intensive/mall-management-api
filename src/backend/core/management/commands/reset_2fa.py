"""Forget a person's authenticator app (lost phone). The next login shows a new QR code.

    python manage.py reset_2fa <username>
"""

from django.core.management.base import BaseCommand, CommandError
from django_otp.plugins.otp_totp.models import TOTPDevice

from core.models import User


class Command(BaseCommand):
    help = "Delete a staff member's authenticator device."

    def add_arguments(self, parser):
        parser.add_argument('username')

    def handle(self, *args, **options):
        user = User.objects.filter(username=options['username']).first()
        if not user:
            raise CommandError('No such user.')
        count, _ = TOTPDevice.objects.filter(user=user).delete()
        self.stdout.write(f'Removed {count} device(s).')
