from django.db import models
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from accounts.models import CustomUser

def validate_course_dates(value):
    if value and value.year < 2000:
        raise ValidationError("Year must be 2000 or later.")

class CourseCategory(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class CourseTag(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Course(models.Model):
    LEVEL_CHOICES = (
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('all_levels', 'All Levels'),
    )
    
    VISIBILITY_CHOICES = (
        ('public', 'Public'),
        ('private', 'Private'),
        ('hidden', 'Hidden'),
    )

    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    )

    # Identifiers & Relations
    course_category = models.ForeignKey(CourseCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='courses')
    course_instructor = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='instructed_courses')
    course_tags = models.ManyToManyField(CourseTag, blank=True, related_name='courses')
    course_code = models.CharField(max_length=50, unique=True, null=True, blank=True)
    
    # Basic Info
    course_title = models.CharField(max_length=255, null=True, blank=True)
    course_slug = models.SlugField(max_length=255, unique=True, null=True, blank=True)
    course_short_description = models.TextField(null=True, blank=True)
    course_description = models.TextField(null=True, blank=True)
    
    # Media
    course_thumbnail = models.ImageField(upload_to='course_thumbnails/', null=True, blank=True)
    course_intro_video = models.FileField(upload_to='course_videos/', null=True, blank=True)
    
    # Details
    course_level = models.CharField(max_length=50, choices=LEVEL_CHOICES, default='beginner', null=True, blank=True)
    course_language = models.CharField(max_length=100, default='English', null=True, blank=True)
    course_duration_minutes = models.PositiveIntegerField(null=True, blank=True, help_text="Total duration in minutes")
    
    # Pricing
    course_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    course_discount_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    course_is_free = models.BooleanField(default=False)
    course_currency = models.CharField(max_length=10, default='INR', null=True, blank=True)
    
    # Status & Visibility
    course_visibility = models.CharField(max_length=50, choices=VISIBILITY_CHOICES, default='public', null=True, blank=True)
    course_status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='draft', null=True, blank=True)
    is_active = models.BooleanField(default=True, help_text="Enable or disable course availability")
    
    # Timings
    course_enrollment_start_date = models.DateTimeField(null=True, blank=True, validators=[validate_course_dates])
    course_enrollment_end_date = models.DateTimeField(null=True, blank=True, validators=[validate_course_dates])
    course_access_duration_days = models.PositiveIntegerField(null=True, blank=True, help_text="Days of access after enrollment")
    
    # Content Metadata
    course_learning_outcomes = models.TextField(null=True, blank=True, help_text="What will students learn?")
    course_requirements = models.TextField(null=True, blank=True, help_text="Prerequisites")
    course_target_audience = models.TextField(null=True, blank=True, help_text="Who is this course for?")
    
    # SEO
    course_meta_title = models.CharField(max_length=255, null=True, blank=True)
    course_meta_description = models.TextField(null=True, blank=True)
    
    # Audit & Timestamps
    created_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_courses')
    updated_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_courses')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if self.course_title and not self.course_slug:
            self.course_slug = slugify(self.course_title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.course_title or "Untitled Course"


# ==========================================
# CURRICULUM MANAGEMENT: SECTIONS & LESSONS
# ==========================================

class CourseSection(models.Model):
    """
    Represents a Chapter or Section/Module within a Course (e.g. 'Module 1: Introduction to Python')
    """
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='sections')
    title = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    order = models.PositiveIntegerField(default=1, help_text="Ordering sequence within the course")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.course.course_title} - {self.title}"

    @property
    def total_lessons(self):
        return self.lessons.count()

    @property
    def total_duration_minutes(self):
        return sum(lesson.duration_minutes or 0 for lesson in self.lessons.all())


class Lesson(models.Model):
    """
    Represents an individual content unit (Video, Article, PDF, Quiz) within a Section
    """
    LESSON_TYPE_CHOICES = (
        ('video', 'Video Lesson'),
        ('document', 'PDF / Document'),
        ('text', 'Article / Rich Text'),
        ('quiz', 'Quiz / Assessment'),
    )

    section = models.ForeignKey(CourseSection, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=255)
    lesson_type = models.CharField(max_length=20, choices=LESSON_TYPE_CHOICES, default='video')
    
    # Content Fields
    video_url = models.URLField(max_length=500, null=True, blank=True, help_text="YouTube, Vimeo, or direct MP4 URL")
    video_file = models.FileField(upload_to='course_lessons/videos/', null=True, blank=True)
    document_file = models.FileField(upload_to='course_lessons/documents/', null=True, blank=True, help_text="PDF or lecture slides")
    content = models.TextField(null=True, blank=True, help_text="Rich text / markdown content for reading")
    
    # Metadata
    duration_minutes = models.PositiveIntegerField(default=0, help_text="Duration in minutes")
    order = models.PositiveIntegerField(default=1, help_text="Ordering sequence within section")
    is_free_preview = models.BooleanField(default=False, help_text="Can be watched without buying the course")
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.section.title} - {self.title}"


class LessonResource(models.Model):
    """
    Supplementary files attached to a lesson (Source code, datasets, cheatsheets)
    """
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='resources')
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to='course_lessons/resources/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.lesson.title} - {self.title}"


# ==========================================
# MODULE 1: MEDIA & ASSET LIBRARY
# ==========================================

class MediaAsset(models.Model):
    """
    Central repository for videos, documents, slides, and zip archives
    """
    ASSET_TYPE_CHOICES = (
        ('video', 'Video'),
        ('document', 'PDF / Document'),
        ('image', 'Image'),
        ('audio', 'Audio'),
        ('archive', 'ZIP / Archive'),
        ('other', 'Other'),
    )

    title = models.CharField(max_length=255)
    file = models.FileField(upload_to='media_library/')
    asset_type = models.CharField(max_length=20, choices=ASSET_TYPE_CHOICES, default='document')
    file_size_bytes = models.PositiveBigIntegerField(default=0)
    uploaded_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='uploaded_assets')
    description = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if self.file and hasattr(self.file, 'size') and self.file.size:
            self.file_size_bytes = self.file.size
        # Auto detect type from extension
        if self.file and not self.asset_type:
            ext = str(self.file.name).split('.')[-1].lower()
            if ext in ['mp4', 'mkv', 'avi', 'mov', 'webm']:
                self.asset_type = 'video'
            elif ext in ['pdf', 'doc', 'docx', 'ppt', 'pptx', 'xls', 'xlsx']:
                self.asset_type = 'document'
            elif ext in ['jpg', 'jpeg', 'png', 'gif', 'webp', 'svg']:
                self.asset_type = 'image'
            elif ext in ['zip', 'rar', 'tar', 'gz']:
                self.asset_type = 'archive'
        super().save(*args, **kwargs)

    @property
    def file_size_display(self):
        bytes_val = self.file_size_bytes or 0
        if bytes_val < 1024:
            return f"{bytes_val} B"
        elif bytes_val < 1024 * 1024:
            return f"{bytes_val / 1024:.1f} KB"
        else:
            return f"{bytes_val / (1024 * 1024):.1f} MB"

    def __str__(self):
        return self.title


# ==========================================
# MODULE 2: CERTIFICATES MANAGEMENT
# ==========================================

class Certificate(models.Model):
    """
    Verified course completion certificate issued to students
    """
    certificate_id = models.CharField(max_length=50, unique=True, help_text="e.g. CERT-2026-000123")
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='certificates')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='issued_certificates')
    instructor = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='signed_certificates')
    issue_date = models.DateField(auto_now_add=True)
    grade = models.CharField(max_length=10, default='A+')
    score_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=100.00)
    pdf_file = models.FileField(upload_to='certificates/', null=True, blank=True)
    is_valid = models.BooleanField(default=True, help_text="Can be revoked by admin if violated")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'course')
        ordering = ['-issue_date']

    def save(self, *args, **kwargs):
        if not self.certificate_id:
            import uuid
            self.certificate_id = f"CERT-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.certificate_id} - {self.student.get_full_name() or self.student.email} ({self.course.course_title})"
