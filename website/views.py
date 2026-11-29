from django.shortcuts import render

def landing_page(request):
    return render(request, 'user/index.html')

def login_view(request):
    return render(request, 'user/login.html')

def signup_view(request):
    return render(request, 'user/signup.html')

def otp_view(request):
    return render(request, 'user/otp.html')

from django.contrib.auth.decorators import login_required
from .forms import UserProfileForm
from django.contrib import messages
from django.shortcuts import redirect
from django.contrib.auth import logout
from functools import wraps

def role_required(allowed_roles):
    """
    Decorator to restrict view access to specific roles.
    Superusers always have access.
    Unauthorized users are redirected to their own dashboard with a warning message.
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('landing_page')
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
                
            role_name = request.user.role.name.lower() if hasattr(request.user, 'role') and request.user.role else ''
            if any(role.lower() in role_name for role in allowed_roles):
                return view_func(request, *args, **kwargs)
                
            messages.error(request, "Access Denied: You do not have permission to view that dashboard.")
            return redirect('dashboard')
        return _wrapped_view
    return decorator

@login_required(login_url='/')
def dashboard_view(request):
    role_name = request.user.role.name.lower() if hasattr(request.user, 'role') and request.user.role else ''
    
    if request.user.is_superuser or 'admin' in role_name or 'manager' in role_name or 'head' in role_name:
        return redirect('admin_dashboard')
    elif 'instructor' in role_name or 'teacher' in role_name:
        return redirect('instructor_dashboard')
    else:
        return redirect('student_dashboard')

@login_required(login_url='/')
@role_required(['admin', 'superadmin', 'manager', 'head'])
@login_required(login_url='/')
@role_required(['admin'])
def admin_dashboard(request):
    from django.db.models import Sum
    from accounts.models import CustomUser
    from courses.models import Course
    from automation.models import Enrollment, PaymentTransaction, ReminderSchedule

    total_revenue = (
        PaymentTransaction.objects.filter(status=PaymentTransaction.STATUS_PAID)
        .aggregate(total=Sum('amount'))['total']
        or 0
    )
    return render(request, 'admin/dashboards/admin_dashboard.html', {
        'total_students': CustomUser.objects.filter(role__name__iexact='student').count(),
        'total_instructors': CustomUser.objects.filter(role__name__iexact='instructor').count(),
        'total_courses': Course.objects.count(),
        'active_courses': Course.objects.filter(is_active=True).count(),
        'total_enrollments': Enrollment.objects.count(),
        'total_revenue': total_revenue,
        'pending_reminders': ReminderSchedule.objects.filter(is_sent=False).count(),
        'recent_enrollments': Enrollment.objects.select_related('student', 'course')[:8],
    })

@login_required(login_url='/')
@role_required(['instructor', 'teacher'])
def instructor_dashboard(request):
    from django.db.models import Sum
    from courses.models import Course
    from automation.models import Enrollment, PaymentTransaction

    my_courses = Course.objects.filter(course_instructor=request.user)
    my_enrollments = Enrollment.objects.select_related('student', 'course').filter(course__course_instructor=request.user)
    my_revenue = (
        PaymentTransaction.objects.filter(
            enrollment__course__course_instructor=request.user,
            status=PaymentTransaction.STATUS_PAID,
        ).aggregate(total=Sum('amount'))['total']
        or 0
    )
    return render(request, 'admin/dashboards/instructor_dashboard.html', {
        'courses': my_courses[:10],
        'total_courses': my_courses.count(),
        'active_courses': my_courses.filter(is_active=True).count(),
        'total_students': my_enrollments.count(),
        'total_revenue': my_revenue,
        'recent_enrollments': my_enrollments[:10],
    })

@login_required(login_url='/')
@role_required(['student'])
def student_dashboard(request):
    from automation.models import Enrollment, PaymentTransaction, ReminderSchedule

    my_enrollments = Enrollment.objects.select_related('course').filter(student=request.user)
    my_payments = PaymentTransaction.objects.select_related('enrollment__course', 'invoice').filter(enrollment__student=request.user)
    my_reminders = ReminderSchedule.objects.select_related('course').filter(student=request.user)
    return render(request, 'admin/dashboards/student_dashboard.html', {
        'enrollments': my_enrollments,
        'total_enrolled': my_enrollments.count(),
        'completed_courses': my_enrollments.filter(status=Enrollment.STATUS_COMPLETED).count(),
        'payments': my_payments[:10],
        'reminders': my_reminders[:10],
    })

@login_required(login_url='/')
def profile_view(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect(request.META.get('HTTP_REFERER', 'profile'))
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'user/profile.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('landing_page')
