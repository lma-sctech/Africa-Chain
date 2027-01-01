import time
from django.core.management.base import BaseCommand
from django.utils.timezone import now
from django.db import close_old_connections
from hub.planning import tick
from hub.monitor import record


class Command(BaseCommand):
    def handle(self, **options):
        previous = None
        while True:
            close_old_connections()
            current = now()
            tick(previous, current)
            record("clock")
            previous = current
            time.sleep(5)
