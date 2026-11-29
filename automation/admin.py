from django.contrib import admin
from .models import (
    Enrollment,
    Invoice,
    LessonProgress,
    NotificationLog,
    PaymentTransaction,
    ReminderSchedule,
)

admin.site.register(Enrollment)
admin.site.register(LessonProgress)
admin.site.register(PaymentTransaction)
admin.site.register(Invoice)
admin.site.register(ReminderSchedule)
admin.site.register(NotificationLog)
