from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import (
    Enrollment,
    Invoice,
    LessonProgress,
    NotificationLog,
    PaymentTransaction,
    ReminderSchedule,
)
from .serializers import (
    EnrollmentSerializer,
    InvoiceSerializer,
    LessonProgressSerializer,
    NotificationLogSerializer,
    PaymentTransactionSerializer,
    ReminderScheduleSerializer,
)
from .services import NotificationDispatcher, PaymentGatewayService


class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAuthenticated]


class LessonProgressViewSet(viewsets.ModelViewSet):
    queryset = LessonProgress.objects.all()
    serializer_class = LessonProgressSerializer
    permission_classes = [IsAuthenticated]


class PaymentTransactionViewSet(viewsets.ModelViewSet):
    queryset = PaymentTransaction.objects.all()
    serializer_class = PaymentTransactionSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['post'])
    def create_order(self, request):
        enrollment_id = request.data.get('enrollment')
        amount = request.data.get('amount')
        currency = request.data.get('currency', 'INR')
        gateway = request.data.get('gateway', 'RAZORPAY')
        if not enrollment_id or not amount:
            return Response(
                {'detail': 'enrollment and amount are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        enrollment = Enrollment.objects.get(pk=enrollment_id)
        payment = PaymentGatewayService.create_order(enrollment, amount, currency, gateway)
        return Response(PaymentTransactionSerializer(payment).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'])
    def verify_payment(self, request):
        order_id = request.data.get('gateway_order_id')
        payment_id = request.data.get('gateway_payment_id')
        signature = request.data.get('gateway_signature')
        if not all([order_id, payment_id, signature]):
            return Response(
                {'detail': 'gateway_order_id, gateway_payment_id, and gateway_signature are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        payment, invoice, ok = PaymentGatewayService.verify_and_complete(order_id, payment_id, signature)
        if not ok:
            return Response(
                {'detail': 'Invalid payment signature.', 'payment': PaymentTransactionSerializer(payment).data},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response({
            'payment': PaymentTransactionSerializer(payment).data,
            'invoice': InvoiceSerializer(invoice).data,
        })


class InvoiceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Invoice.objects.all()
    serializer_class = InvoiceSerializer
    permission_classes = [IsAuthenticated]


class ReminderScheduleViewSet(viewsets.ModelViewSet):
    queryset = ReminderSchedule.objects.all()
    serializer_class = ReminderScheduleSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['post'])
    def trigger_due(self, request):
        due = ReminderSchedule.objects.filter(is_sent=False, scheduled_at__lte=timezone.now())
        dispatched = 0
        for reminder in due:
            NotificationDispatcher.dispatch_reminder(reminder)
            dispatched += 1
        return Response({'dispatched_count': dispatched})


class NotificationLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = NotificationLog.objects.all()
    serializer_class = NotificationLogSerializer
    permission_classes = [IsAuthenticated]
