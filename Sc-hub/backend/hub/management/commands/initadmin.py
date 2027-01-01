import sys
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    def handle(self, **options):
        password = sys.stdin.readline().strip()
        if len(password) < 20:
            raise ValueError("Mot de passe trop court")
        users = get_user_model().objects
        if not users.filter(username="admin").exists():
            users.create_user("admin", password=password, is_staff=True)
