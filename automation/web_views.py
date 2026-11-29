from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import redirect, render
from django.utils import timezone

from courses.models import Course
from .models import Enrollment, Invoice, NotificationLog, PaymentTransaction, ReminderSchedule
from .services import NotificationDispatcher


@login_required
def automation_dashboard(request):
    if request.method == 'POST' and request.POST.get('action') == 'trigger_due_reminders':
        due = ReminderSchedule.objects.filter(is_sent=False, scheduled_at__lte=timezone.now())
        count = 0
        for reminder in due:
            NotificationDispatcher.dispatch_reminder(reminder)
            count += 1
        messages.success(request, f'Dispatched {count} due reminder(s) via WhatsApp/SMS/Email.')
        return redirect('automation_dashboard')

    role_name = str(getattr(request.user, 'role', '') or '').lower()
    if request.user.is_superuser or role_name == 'admin':
        courses_qs = Course.objects.filter(is_active=True)
        enrollments_qs = Enrollment.objects.select_related('student', 'course')
        payments_qs = PaymentTransaction.objects.select_related('enrollment__student', 'enrollment__course', 'invoice')
        reminders_qs = ReminderSchedule.objects.select_related('student', 'course')
        invoices_count = Invoice.objects.count()
    elif role_name == 'instructor':
        courses_qs = Course.objects.filter(is_active=True, course_instructor=request.user)
        enrollments_qs = Enrollment.objects.select_related('student', 'course').filter(course__course_instructor=request.user)
        payments_qs = PaymentTransaction.objects.select_related('enrollment__student', 'enrollment__course', 'invoice').filter(enrollment__course__course_instructor=request.user)
        reminders_qs = ReminderSchedule.objects.select_related('student', 'course').filter(course__course_instructor=request.user)
        invoices_count = Invoice.objects.filter(payment__enrollment__course__course_instructor=request.user).count()
    else:
        # Student: show only their own enrollments, payments, invoices, and reminders
        courses_qs = Course.objects.filter(is_active=True, lms_enrollments__student=request.user).distinct()
        enrollments_qs = Enrollment.objects.select_related('student', 'course').filter(student=request.user)
        payments_qs = PaymentTransaction.objects.select_related('enrollment__student', 'enrollment__course', 'invoice').filter(enrollment__student=request.user)
        reminders_qs = ReminderSchedule.objects.select_related('student', 'course').filter(student=request.user)
        invoices_count = Invoice.objects.filter(payment__enrollment__student=request.user).count()

    total_revenue = (
        payments_qs.filter(status=PaymentTransaction.STATUS_PAID)
        .aggregate(total=Sum('amount'))['total']
        or 0
    )

    context = {
        'enrollments': enrollments_qs[:15],
        'payments': payments_qs[:15],
        'reminders': reminders_qs[:15],
        'logs': NotificationLog.objects.all()[:15],
        'total_enrollments': enrollments_qs.count(),
        'total_paid': payments_qs.filter(status=PaymentTransaction.STATUS_PAID).count(),
        'total_revenue': total_revenue,
        'total_invoices': invoices_count,
        'pending_reminders': reminders_qs.filter(is_sent=False).count(),
        'active_courses': courses_qs.count(),
    }
    return render(request, 'admin/automation_dashboard.html', context)
