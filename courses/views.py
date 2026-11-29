from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib import messages
from accounts.views import AdminRequiredMixin
from .models import Course, CourseCategory, CourseTag, CourseSection, Lesson, LessonResource, MediaAsset, Certificate

# --- CATEGORY VIEWS ---
class CategoryListView(AdminRequiredMixin, ListView):
    model = CourseCategory
    template_name = 'admin/courses/category_list.html'
    context_object_name = 'categories'

class CategoryCreateView(AdminRequiredMixin, SuccessMessageMixin, CreateView):
    model = CourseCategory
    template_name = 'admin/courses/category_form.html'
    fields = ['name', 'slug']
    success_url = reverse_lazy('category_list')
    success_message = "Category created successfully!"

class CategoryUpdateView(AdminRequiredMixin, SuccessMessageMixin, UpdateView):
    model = CourseCategory
    template_name = 'admin/courses/category_form.html'
    fields = ['name', 'slug']
    success_url = reverse_lazy('category_list')
    success_message = "Category updated successfully!"

class CategoryDeleteView(AdminRequiredMixin, DeleteView):
    model = CourseCategory
    template_name = 'admin/courses/category_confirm_delete.html'
    success_url = reverse_lazy('category_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Category deleted successfully!")
        return super().form_valid(form)

# --- TAG VIEWS ---
class TagListView(AdminRequiredMixin, ListView):
    model = CourseTag
    template_name = 'admin/courses/tag_list.html'
    context_object_name = 'tags'

class TagCreateView(AdminRequiredMixin, SuccessMessageMixin, CreateView):
    model = CourseTag
    template_name = 'admin/courses/tag_form.html'
    fields = ['name', 'slug']
    success_url = reverse_lazy('tag_list')
    success_message = "Tag created successfully!"

class TagUpdateView(AdminRequiredMixin, SuccessMessageMixin, UpdateView):
    model = CourseTag
    template_name = 'admin/courses/tag_form.html'
    fields = ['name', 'slug']
    success_url = reverse_lazy('tag_list')
    success_message = "Tag updated successfully!"

class TagDeleteView(AdminRequiredMixin, DeleteView):
    model = CourseTag
    template_name = 'admin/courses/tag_confirm_delete.html'
    success_url = reverse_lazy('tag_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Tag deleted successfully!")
        return super().form_valid(form)

# --- COURSE VIEWS ---
class CourseListView(AdminRequiredMixin, ListView):
    model = Course
    template_name = 'admin/courses/course_list.html'
    context_object_name = 'courses'

class CourseCreateView(AdminRequiredMixin, SuccessMessageMixin, CreateView):
    model = Course
    template_name = 'admin/courses/course_form.html'
    fields = [
        'course_category', 'course_tags', 'course_instructor', 'course_code', 'course_title',
        'course_slug', 'course_short_description', 'course_description',
        'course_thumbnail', 'course_intro_video', 'course_level',
        'course_language', 'course_duration_minutes', 'course_price',
        'course_discount_price', 'course_is_free', 'course_currency',
        'course_visibility', 'course_status', 'course_enrollment_start_date',
        'course_enrollment_end_date', 'course_access_duration_days',
        'course_learning_outcomes', 'course_requirements', 'course_target_audience',
        'course_meta_title', 'course_meta_description'
    ]
    success_url = reverse_lazy('course_list')
    success_message = "Course created successfully!"

class CourseUpdateView(AdminRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Course
    template_name = 'admin/courses/course_form.html'
    fields = [
        'course_category', 'course_tags', 'course_instructor', 'course_code', 'course_title',
        'course_slug', 'course_short_description', 'course_description',
        'course_thumbnail', 'course_intro_video', 'course_level',
        'course_language', 'course_duration_minutes', 'course_price',
        'course_discount_price', 'course_is_free', 'course_currency',
        'course_visibility', 'course_status', 'course_enrollment_start_date',
        'course_enrollment_end_date', 'course_access_duration_days',
        'course_learning_outcomes', 'course_requirements', 'course_target_audience',
        'course_meta_title', 'course_meta_description'
    ]
    success_url = reverse_lazy('course_list')
    success_message = "Course updated successfully!"

class CourseDeleteView(AdminRequiredMixin, DeleteView):
    model = Course
    template_name = 'admin/courses/course_confirm_delete.html'
    success_url = reverse_lazy('course_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Course deleted successfully!")
        return super().form_valid(form)


# ==========================================
# CURRICULUM MANAGEMENT VIEWS (SECTIONS & LESSONS)
# ==========================================

class CourseCurriculumView(AdminRequiredMixin, DetailView):
    """
    Curriculum Builder view showing all sections, lessons, and add/edit triggers
    """
    model = Course
    template_name = 'admin/courses/course_curriculum.html'
    context_object_name = 'course'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['sections'] = self.object.sections.prefetch_related('lessons').order_by('order', 'id')
        return context


class SectionCreateView(AdminRequiredMixin, CreateView):
    model = CourseSection
    fields = ['title', 'description', 'order', 'is_active']

    def form_valid(self, form):
        course = get_object_or_404(Course, id=self.kwargs['course_id'])
        form.instance.course = course
        messages.success(self.request, f"Section '{form.instance.title}' created successfully!")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('course_curriculum', kwargs={'pk': self.kwargs['course_id']})


class SectionUpdateView(AdminRequiredMixin, UpdateView):
    model = CourseSection
    fields = ['title', 'description', 'order', 'is_active']

    def form_valid(self, form):
        messages.success(self.request, "Section updated successfully!")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('course_curriculum', kwargs={'pk': self.object.course_id})


class SectionDeleteView(AdminRequiredMixin, DeleteView):
    model = CourseSection

    def get_success_url(self):
        course_id = self.object.course_id
        messages.success(self.request, "Section deleted successfully!")
        return reverse('course_curriculum', kwargs={'pk': course_id})


class LessonCreateView(AdminRequiredMixin, CreateView):
    model = Lesson
    fields = ['title', 'lesson_type', 'video_url', 'video_file', 'document_file', 'content', 'duration_minutes', 'order', 'is_free_preview', 'is_active']
    template_name = 'admin/courses/lesson_form.html'

    def form_valid(self, form):
        section = get_object_or_404(CourseSection, id=self.kwargs['section_id'])
        form.instance.section = section
        messages.success(self.request, f"Lesson '{form.instance.title}' created successfully!")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['section'] = get_object_or_404(CourseSection, id=self.kwargs['section_id'])
        return context

    def get_success_url(self):
        return reverse('course_curriculum', kwargs={'pk': self.object.section.course_id})


class LessonUpdateView(AdminRequiredMixin, UpdateView):
    model = Lesson
    fields = ['title', 'lesson_type', 'video_url', 'video_file', 'document_file', 'content', 'duration_minutes', 'order', 'is_free_preview', 'is_active']
    template_name = 'admin/courses/lesson_form.html'

    def form_valid(self, form):
        messages.success(self.request, f"Lesson '{form.instance.title}' updated successfully!")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['section'] = self.object.section
        return context

    def get_success_url(self):
        return reverse('course_curriculum', kwargs={'pk': self.object.section.course_id})


class LessonDeleteView(AdminRequiredMixin, DeleteView):
    model = Lesson

    def get_success_url(self):
        course_id = self.object.section.course_id
        messages.success(self.request, "Lesson deleted successfully!")
        return reverse('course_curriculum', kwargs={'pk': course_id})


# ==========================================
# 1. PENDING APPROVALS VIEWS
# ==========================================

class PendingApprovalsListView(AdminRequiredMixin, ListView):
    model = Course
    template_name = 'admin/courses/pending_approvals.html'
    context_object_name = 'courses'

    def get_queryset(self):
        # Courses in 'draft' or not yet published
        return Course.objects.filter(course_status='draft').select_related('course_category', 'course_instructor').order_by('-created_at')


def approve_course(request, pk):
    course = get_object_or_404(Course, pk=pk)
    course.course_status = 'published'
    course.save()
    messages.success(request, f"Course '{course.course_title}' has been APPROVED and published!")
    return redirect('pending_approvals')


def reject_course(request, pk):
    course = get_object_or_404(Course, pk=pk)
    course.course_status = 'archived'
    course.save()
    messages.warning(request, f"Course '{course.course_title}' was rejected and moved to archive.")
    return redirect('pending_approvals')


# ==========================================
# 2. VIDEO & ASSET LIBRARY VIEWS
# ==========================================

class AssetLibraryListView(AdminRequiredMixin, ListView):
    model = MediaAsset
    template_name = 'admin/courses/asset_library.html'
    context_object_name = 'assets'

    def get_queryset(self):
        qs = MediaAsset.objects.select_related('uploaded_by').order_by('-created_at')
        asset_type = self.request.GET.get('type')
        if asset_type and asset_type != 'all':
            qs = qs.filter(asset_type=asset_type)
        return qs


class AssetUploadView(AdminRequiredMixin, CreateView):
    model = MediaAsset
    fields = ['title', 'file', 'asset_type', 'description']
    success_url = reverse_lazy('asset_library')

    def form_valid(self, form):
        form.instance.uploaded_by = self.request.user
        messages.success(self.request, f"Asset '{form.instance.title}' uploaded to library successfully!")
        return super().form_valid(form)


class AssetDeleteView(AdminRequiredMixin, DeleteView):
    model = MediaAsset
    success_url = reverse_lazy('asset_library')

    def form_valid(self, form):
        messages.success(self.request, "Asset deleted from library.")
        return super().form_valid(form)


# ==========================================
# 3. CERTIFICATES MANAGEMENT VIEWS
# ==========================================

class CertificateListView(AdminRequiredMixin, ListView):
    model = Certificate
    template_name = 'admin/courses/certificate_list.html'
    context_object_name = 'certificates'

    def get_queryset(self):
        return Certificate.objects.select_related('student', 'course', 'instructor').order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from accounts.models import CustomUser
        context['students'] = CustomUser.objects.filter(is_active=True).order_by('first_name', 'email')
        context['courses'] = Course.objects.all().order_by('course_title')
        return context


class CertificateCreateView(AdminRequiredMixin, CreateView):
    model = Certificate
    fields = ['student', 'course', 'instructor', 'grade', 'score_percentage', 'is_valid']
    success_url = reverse_lazy('certificate_list')

    def form_valid(self, form):
        messages.success(self.request, "Certificate issued successfully!")
        return super().form_valid(form)


def toggle_certificate_validity(request, pk):
    cert = get_object_or_404(Certificate, pk=pk)
    cert.is_valid = not cert.is_valid
    cert.save()
    status_str = "activated" if cert.is_valid else "revoked"
    messages.success(request, f"Certificate {cert.certificate_id} has been {status_str}.")
    return redirect('certificate_list')


def verify_certificate_public(request, certificate_id):
    """
    Public verification page for employers, LinkedIn or students to verify certificate
    """
    cert = get_object_or_404(Certificate, certificate_id=certificate_id)
    return render(request, 'admin/courses/verify_certificate.html', {'cert': cert})


def toggle_course_active(request, pk):
    course = get_object_or_404(Course, pk=pk)
    course.is_active = not course.is_active
    if request.user.is_authenticated:
        course.updated_by = request.user
    course.save(update_fields=['is_active', 'updated_by', 'updated_at'])
    state = "enabled" if course.is_active else "disabled"
    messages.success(request, f"Course '{course.course_title}' has been {state}.")
    return redirect(request.META.get('HTTP_REFERER', 'course_list'))


def course_detail_admin(request, pk):
    course = get_object_or_404(
        Course.objects.select_related('course_category', 'course_instructor', 'created_by', 'updated_by'),
        pk=pk,
    )
    enrollments = course.lms_enrollments.select_related('student').all()
    total_lessons = sum(section.lessons.count() for section in course.sections.all())
    return render(request, 'admin/courses/course_detail.html', {
        'course': course,
        'enrollments': enrollments,
        'total_lessons': total_lessons,
    })
