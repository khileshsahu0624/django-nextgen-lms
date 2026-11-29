import hashlib
import hmac
from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.utils import timezone

from courses.models import Course, CourseCategory, CourseSection, Lesson
from .models import Enrollment, Invoice, LessonProgress, NotificationLog, PaymentTransaction, ReminderSchedule
from .services import NotificationDispatcher, PaymentGatewayService

User = get_user_model()


class AutomationWorkflowTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            username='student1',
            email='student1@example.com',
            password='password123',
        )
        self.category = CourseCategory.objects.create(name='Backend', slug='backend')
        self.course = Course.objects.create(
            title='Django Mastery',
            slug='django-mastery',
            category=self.category,
            instructor=self.student,
            price=4999.00,
        )
        self.section = CourseSection.objects.create(course=self.course, title='Intro', order=1)
        self.lesson = Lesson.objects.create(section=self.section, title='Setup', order=1)
        self.enrollment = Enrollment.objects.create(student=self.student, course=self.course)

    def test_progress_tracking_updates_enrollment(self):
        LessonProgress.objects.create(
            enrollment=self.enrollment,
            lesson=self.lesson,
            is_completed=True,
        )
        self.enrollment.refresh_from_db()
        self.assertEqual(float(self.enrollment.progress_percent), 100.0)
        self.assertEqual(self.enrollment.status, Enrollment.STATUS_COMPLETED)

    def test_payment_verification_generates_invoice(self):
        payment = PaymentGatewayService.create_order(self.enrollment, amount=4999.00)
        secret = getattr(settings, 'PAYMENT_GATEWAY_SECRET', 'dev_payment_secret')
        payment_id = 'pay_test123'
        sig = hmac.new(
            secret.encode('utf-8'),
            f'{payment.gateway_order_id}|{payment_id}'.encode('utf-8'),
            hashlib.sha256,
        ).hexdigest()

        updated_payment, invoice, ok = PaymentGatewayService.verify_and_complete(
            payment.gateway_order_id, payment_id, sig
        )
        self.assertTrue(ok)
        self.assertEqual(updated_payment.status, PaymentTransaction.STATUS_PAID)
        self.assertIsNotNone(invoice)
        self.assertEqual(Invoice.objects.count(), 1)

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_multichannel_reminder_dispatch(self):
        reminder = ReminderSchedule.objects.create(
            student=self.student,
            course=self.course,
            reminder_type=ReminderSchedule.TYPE_FEE,
            channel=ReminderSchedule.CHANNEL_ALL,
            subject='Fee Due',
            message='Your LMS fee is due tomorrow.',
            scheduled_at=timezone.now(),
        )
        logs = NotificationDispatcher.dispatch_reminder(reminder)
        reminder.refresh_from_db()
        self.assertTrue(reminder.is_sent)
        self.assertEqual(len(logs), 3)
        self.assertEqual(NotificationLog.objects.count(), 3)
