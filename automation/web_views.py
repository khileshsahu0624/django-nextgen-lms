from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Enrollment, Invoice, NotificationLog, PaymentTransaction, ReminderSchedule


@login_required
def automation_dashboard(request):
    context = {
        'enrollments': Enrollment.objects.select_related('student', 'course')[:20],
        'payments': PaymentTransaction.objects.select_related('enrollment__student', 'enrollment__course')[:20],
        'invoices': Invoice.objects.select_related('payment')[:20],
        'reminders': ReminderSchedule.objects.select_related('student', 'course')[:20],
        'logs': NotificationLog.objects.all()[:20],
        'total_enrollments': Enrollment.objects.count(),
        'total_paid': PaymentTransaction.objects.filter(status=PaymentTransaction.STATUS_PAID).count(),
        'total_invoices': Invoice.objects.count(),
        'pending_reminders': ReminderSchedule.objects.filter(is_sent=False).count(),
    }
    return render(request, 'admin/automation_dashboard.html', context)
