import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone


class Enrollment(models.Model):
    STATUS_ACTIVE = 'ACTIVE'
    STATUS_COMPLETED = 'COMPLETED'
    STATUS_CANCELLED = 'CANCELLED'
    STATUS_CHOICES = [
        (STATUS_ACTIVE, 'Active'),
        (STATUS_COMPLETED, 'Completed'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='lms_enrollments',
    )
    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.CASCADE,
        related_name='lms_enrollments',
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
    progress_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('student', 'course')
        ordering = ['-enrolled_at']

    def recalculate_progress(self):
        total_lessons = self.course.sections.aggregate(
            total=models.Count('lessons')
        )['total'] or 0
        if total_lessons == 0:
            self.progress_percent = 0.00
        else:
            completed_lessons = self.lesson_progress.filter(is_completed=True).count()
            self.progress_percent = round((completed_lessons / total_lessons) * 100, 2)
            if self.progress_percent >= 100 and self.status != self.STATUS_COMPLETED:
                self.status = self.STATUS_COMPLETED
                self.completed_at = timezone.now()
        self.save(update_fields=['progress_percent', 'status', 'completed_at'])

    def __str__(self):
        return f"{self.student} -> {self.course} ({self.progress_percent}%)"


class LessonProgress(models.Model):
    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.CASCADE,
        related_name='lesson_progress',
    )
    lesson = models.ForeignKey(
        'courses.Lesson',
        on_delete=models.CASCADE,
        related_name='student_progress',
    )
    is_completed = models.BooleanField(default=False)
    time_spent_seconds = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('enrollment', 'lesson')

    def save(self, *args, **kwargs):
        if self.is_completed and not self.completed_at:
            self.completed_at = timezone.now()
        super().save(*args, **kwargs)
        self.enrollment.recalculate_progress()

    def __str__(self):
        return f"{self.enrollment.student} - {self.lesson} ({'Done' if self.is_completed else 'In Progress'})"


class PaymentTransaction(models.Model):
    STATUS_PENDING = 'PENDING'
    STATUS_PAID = 'PAID'
    STATUS_FAILED = 'FAILED'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_PAID, 'Paid'),
        (STATUS_FAILED, 'Failed'),
    ]

    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.CASCADE,
        related_name='payments',
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='INR')
    gateway = models.CharField(max_length=30, default='RAZORPAY')
    gateway_order_id = models.CharField(max_length=120, unique=True)
    gateway_payment_id = models.CharField(max_length=120, blank=True, default='')
    gateway_signature = models.CharField(max_length=255, blank=True, default='')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.gateway_order_id} - {self.amount} {self.currency} ({self.status})"


class Invoice(models.Model):
    payment = models.OneToOneField(
        PaymentTransaction,
        on_delete=models.CASCADE,
        related_name='invoice',
    )
    invoice_number = models.CharField(max_length=50, unique=True)
    billing_name = models.CharField(max_length=150)
    billing_email = models.EmailField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    issued_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, default='Automated LMS Fee Invoice')

    @classmethod
    def generate_for_payment(cls, payment: PaymentTransaction):
        if hasattr(payment, 'invoice'):
            return payment.invoice
        student = payment.enrollment.student
        billing_name = getattr(student, 'get_full_name', lambda: '')() or str(student)
        billing_email = getattr(student, 'email', '') or 'student@example.com'
        invoice_num = f"INV-{timezone.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
        return cls.objects.create(
            payment=payment,
            invoice_number=invoice_num,
            billing_name=billing_name,
            billing_email=billing_email,
            total_amount=payment.amount,
        )

    def __str__(self):
        return f"{self.invoice_number} ({self.total_amount})"


class ReminderSchedule(models.Model):
    TYPE_CLASS = 'CLASS_ALERT'
    TYPE_FEE = 'FEE_ALERT'
    TYPE_CHOICES = [
        (TYPE_CLASS, 'Class Alert'),
        (TYPE_FEE, 'Fee Alert'),
    ]

    CHANNEL_WHATSAPP = 'WHATSAPP'
    CHANNEL_SMS = 'SMS'
    CHANNEL_EMAIL = 'EMAIL'
    CHANNEL_ALL = 'ALL'
    CHANNEL_CHOICES = [
        (CHANNEL_WHATSAPP, 'WhatsApp'),
        (CHANNEL_SMS, 'SMS'),
        (CHANNEL_EMAIL, 'Email (SMTP)'),
        (CHANNEL_ALL, 'All Channels'),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reminders',
    )
    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reminders',
    )
    reminder_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    channel = models.CharField(max_length=20, choices=CHANNEL_CHOICES, default=CHANNEL_ALL)
    subject = models.CharField(max_length=200, default='LMS Reminder')
    message = models.TextField()
    scheduled_at = models.DateTimeField()
    is_sent = models.BooleanField(default=False)
    last_sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['scheduled_at']

    def __str__(self):
        return f"[{self.reminder_type}] {self.student} via {self.channel} @ {self.scheduled_at}"


class NotificationLog(models.Model):
    STATUS_SENT = 'SENT'
    STATUS_DRY_RUN = 'DRY_RUN'
    STATUS_FAILED = 'FAILED'
    STATUS_CHOICES = [
        (STATUS_SENT, 'Sent'),
        (STATUS_DRY_RUN, 'Dry Run'),
        (STATUS_FAILED, 'Failed'),
    ]

    recipient = models.CharField(max_length=150)
    channel = models.CharField(max_length=20)
    subject = models.CharField(max_length=200, blank=True, default='')
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    provider_response = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.channel} -> {self.recipient} ({self.status})"
