from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    EnrollmentViewSet,
    InvoiceViewSet,
    LessonProgressViewSet,
    NotificationLogViewSet,
    PaymentTransactionViewSet,
    ReminderScheduleViewSet,
)

router = DefaultRouter()
router.register(r'enrollments', EnrollmentViewSet, basename='enrollment')
router.register(r'lesson-progress', LessonProgressViewSet, basename='lesson-progress')
router.register(r'payments', PaymentTransactionViewSet, basename='payment')
router.register(r'invoices', InvoiceViewSet, basename='invoice')
router.register(r'reminders', ReminderScheduleViewSet, basename='reminder')
router.register(r'notification-logs', NotificationLogViewSet, basename='notification-log')

urlpatterns = [
    path('', include(router.urls)),
]
