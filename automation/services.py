import hashlib
import hmac
import uuid
import requests
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from .models import Enrollment, Invoice, NotificationLog, PaymentTransaction, ReminderSchedule


class PaymentGatewayService:
    """Handles payment order creation, HMAC-SHA256 verification, and automated invoicing."""

    @staticmethod
    def create_order(enrollment: Enrollment, amount, currency='INR', gateway='RAZORPAY') -> PaymentTransaction:
        key_id = getattr(settings, 'RAZORPAY_KEY_ID', '')
        key_secret = getattr(settings, 'RAZORPAY_KEY_SECRET', '')
        order_id = f"order_{uuid.uuid4().hex[:14]}"

        if gateway == 'RAZORPAY' and key_id and key_secret:
            try:
                import razorpay
                client = razorpay.Client(auth=(key_id, key_secret))
                rzp_order = client.order.create({
                    'amount': int(float(amount) * 100),
                    'currency': currency,
                    'payment_capture': 1,
                })
                order_id = rzp_order.get('id', order_id)
            except Exception:
                pass

        return PaymentTransaction.objects.create(
            enrollment=enrollment,
            amount=amount,
            currency=currency,
            gateway=gateway,
            gateway_order_id=order_id,
            status=PaymentTransaction.STATUS_PENDING,
        )

    @staticmethod
    def verify_signature(order_id: str, payment_id: str, signature: str) -> bool:
        secret = getattr(settings, 'PAYMENT_GATEWAY_SECRET', 'dev_payment_secret')
        payload = f"{order_id}|{payment_id}".encode('utf-8')
        expected = hmac.new(secret.encode('utf-8'), payload, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)

    @classmethod
    def verify_and_complete(cls, order_id: str, payment_id: str, signature: str):
        payment = PaymentTransaction.objects.get(gateway_order_id=order_id)
        if not cls.verify_signature(order_id, payment_id, signature):
            payment.status = PaymentTransaction.STATUS_FAILED
            payment.save(update_fields=['status'])
            return payment, None, False

        payment.gateway_payment_id = payment_id
        payment.gateway_signature = signature
        payment.status = PaymentTransaction.STATUS_PAID
        payment.paid_at = timezone.now()
        payment.save(update_fields=['gateway_payment_id', 'gateway_signature', 'status', 'paid_at'])

        invoice = Invoice.generate_for_payment(payment)
        return payment, invoice, True


class NotificationDispatcher:
    """Dispatches multi-channel alerts via WhatsApp, SMS, and SMTP Email."""

    @staticmethod
    def send_email(recipient_email: str, subject: str, message: str, html_message: str = None) -> NotificationLog:
        if not recipient_email:
            return NotificationLog.objects.create(
                recipient='unknown',
                channel='EMAIL',
                subject=subject,
                message=message,
                status=NotificationLog.STATUS_FAILED,
                provider_response='Missing recipient email',
            )
        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@nextgenlms.local'),
                recipient_list=[recipient_email],
                html_message=html_message,
                fail_silently=False,
            )
            return NotificationLog.objects.create(
                recipient=recipient_email,
                channel='EMAIL',
                subject=subject,
                message=message,
                status=NotificationLog.STATUS_SENT,
                provider_response='SMTP dispatch succeeded',
            )
        except Exception as exc:
            return NotificationLog.objects.create(
                recipient=recipient_email,
                channel='EMAIL',
                subject=subject,
                message=message,
                status=NotificationLog.STATUS_FAILED,
                provider_response=str(exc),
            )

    @staticmethod
    def send_whatsapp(phone: str, message: str) -> NotificationLog:
        api_url = getattr(settings, 'WHATSAPP_API_URL', '')
        api_token = getattr(settings, 'WHATSAPP_API_TOKEN', '')
        if not api_url or not api_token:
            return NotificationLog.objects.create(
                recipient=phone or 'unknown',
                channel='WHATSAPP',
                message=message,
                status=NotificationLog.STATUS_DRY_RUN,
                provider_response='WhatsApp API credentials not configured; logged in dry-run mode.',
            )
        try:
            resp = requests.post(
                api_url,
                headers={'Authorization': f'Bearer {api_token}', 'Content-Type': 'application/json'},
                json={'to': phone, 'type': 'text', 'text': {'body': message}},
                timeout=10,
            )
            status = NotificationLog.STATUS_SENT if resp.ok else NotificationLog.STATUS_FAILED
            return NotificationLog.objects.create(
                recipient=phone,
                channel='WHATSAPP',
                message=message,
                status=status,
                provider_response=f"HTTP {resp.status_code}: {resp.text[:300]}",
            )
        except Exception as exc:
            return NotificationLog.objects.create(
                recipient=phone,
                channel='WHATSAPP',
                message=message,
                status=NotificationLog.STATUS_FAILED,
                provider_response=str(exc),
            )

    @staticmethod
    def send_sms(phone: str, message: str) -> NotificationLog:
        api_url = getattr(settings, 'SMS_API_URL', '')
        api_key = getattr(settings, 'SMS_API_KEY', '')
        if not api_url or not api_key:
            return NotificationLog.objects.create(
                recipient=phone or 'unknown',
                channel='SMS',
                message=message,
                status=NotificationLog.STATUS_DRY_RUN,
                provider_response='SMS API credentials not configured; logged in dry-run mode.',
            )
        try:
            resp = requests.post(
                api_url,
                headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'},
                json={'to': phone, 'message': message},
                timeout=10,
            )
            status = NotificationLog.STATUS_SENT if resp.ok else NotificationLog.STATUS_FAILED
            return NotificationLog.objects.create(
                recipient=phone,
                channel='SMS',
                message=message,
                status=status,
                provider_response=f"HTTP {resp.status_code}: {resp.text[:300]}",
            )
        except Exception as exc:
            return NotificationLog.objects.create(
                recipient=phone,
                channel='SMS',
                message=message,
                status=NotificationLog.STATUS_FAILED,
                provider_response=str(exc),
            )

    @classmethod
    def dispatch_reminder(cls, reminder: ReminderSchedule):
        student = reminder.student
        email = getattr(student, 'email', '')
        phone = getattr(student, 'phone', '') or getattr(student, 'mobile', '') or ''
        logs = []

        if reminder.channel in (ReminderSchedule.CHANNEL_EMAIL, ReminderSchedule.CHANNEL_ALL):
            logs.append(cls.send_email(email, reminder.subject, reminder.message))
        if reminder.channel in (ReminderSchedule.CHANNEL_WHATSAPP, ReminderSchedule.CHANNEL_ALL):
            logs.append(cls.send_whatsapp(phone, reminder.message))
        if reminder.channel in (ReminderSchedule.CHANNEL_SMS, ReminderSchedule.CHANNEL_ALL):
            logs.append(cls.send_sms(phone, reminder.message))

        reminder.is_sent = True
        reminder.last_sent_at = timezone.now()
        reminder.save(update_fields=['is_sent', 'last_sent_at'])
        return logs
