from django.core.management.base import BaseCommand
from django.utils import timezone

from automation.models import ReminderSchedule
from automation.services import NotificationDispatcher


class Command(BaseCommand):
    help = 'Dispatches all due scheduled class and fee reminders via WhatsApp, SMS, and SMTP Email.'

    def handle(self, *args, **options):
        now = timezone.now()
        due_reminders = ReminderSchedule.objects.filter(is_sent=False, scheduled_at__lte=now)
        count = 0
        for reminder in due_reminders:
            NotificationDispatcher.dispatch_reminder(reminder)
            count += 1
        self.stdout.write(self.style.SUCCESS(f'Successfully dispatched {count} scheduled reminder(s).'))
