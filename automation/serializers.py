from rest_framework import serializers
from .models import (
    Enrollment,
    Invoice,
    LessonProgress,
    NotificationLog,
    PaymentTransaction,
    ReminderSchedule,
)


class EnrollmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enrollment
        fields = '__all__'
        read_only_fields = ('progress_percent', 'enrolled_at', 'completed_at')


class LessonProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = LessonProgress
        fields = '__all__'
        read_only_fields = ('completed_at', 'updated_at')


class PaymentTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentTransaction
        fields = '__all__'
        read_only_fields = ('gateway_order_id', 'status', 'created_at', 'paid_at')


class InvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invoice
        fields = '__all__'
        read_only_fields = ('invoice_number', 'issued_at')


class ReminderScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReminderSchedule
        fields = '__all__'
        read_only_fields = ('is_sent', 'last_sent_at', 'created_at')


class NotificationLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationLog
        fields = '__all__'
        read_only_fields = ('created_at',)
