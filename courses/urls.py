from django.urls import path
from .views import (
    CourseListView, CourseCreateView, CourseUpdateView, CourseDeleteView,
    CategoryListView, CategoryCreateView, CategoryUpdateView, CategoryDeleteView,
    TagListView, TagCreateView, TagUpdateView, TagDeleteView,
    CourseCurriculumView, SectionCreateView, SectionUpdateView, SectionDeleteView,
    LessonCreateView, LessonUpdateView, LessonDeleteView,
    PendingApprovalsListView, approve_course, reject_course,
    AssetLibraryListView, AssetUploadView, AssetDeleteView,
    CertificateListView, CertificateCreateView, toggle_certificate_validity, verify_certificate_public,
    toggle_course_active, course_detail_admin,
)

urlpatterns = [
    # Courses
    path('', CourseListView.as_view(), name='course_list'),
    path('create/', CourseCreateView.as_view(), name='course_create'),
    path('update/<int:pk>/', CourseUpdateView.as_view(), name='course_update'),
    path('delete/<int:pk>/', CourseDeleteView.as_view(), name='course_delete'),
    path('<int:pk>/detail/', course_detail_admin, name='course_detail_admin'),
    path('<int:pk>/toggle-active/', toggle_course_active, name='toggle_course_active'),
    
    # Curriculum Builder
    path('<int:pk>/curriculum/', CourseCurriculumView.as_view(), name='course_curriculum'),
    path('<int:course_id>/sections/create/', SectionCreateView.as_view(), name='section_create'),
    path('sections/<int:pk>/update/', SectionUpdateView.as_view(), name='section_update'),
    path('sections/<int:pk>/delete/', SectionDeleteView.as_view(), name='section_delete'),
    
    path('sections/<int:section_id>/lessons/create/', LessonCreateView.as_view(), name='lesson_create'),
    path('lessons/<int:pk>/update/', LessonUpdateView.as_view(), name='lesson_update'),
    path('lessons/<int:pk>/delete/', LessonDeleteView.as_view(), name='lesson_delete'),

    # Categories
    path('categories/', CategoryListView.as_view(), name='category_list'),
    path('categories/create/', CategoryCreateView.as_view(), name='category_create'),
    path('categories/update/<int:pk>/', CategoryUpdateView.as_view(), name='category_update'),
    path('categories/delete/<int:pk>/', CategoryDeleteView.as_view(), name='category_delete'),
    
    # Tags
    path('tags/', TagListView.as_view(), name='tag_list'),
    path('tags/create/', TagCreateView.as_view(), name='tag_create'),
    path('tags/update/<int:pk>/', TagUpdateView.as_view(), name='tag_update'),
    path('tags/delete/<int:pk>/', TagDeleteView.as_view(), name='tag_delete'),

    # Pending Approvals
    path('pending-approvals/', PendingApprovalsListView.as_view(), name='pending_approvals'),
    path('pending-approvals/<int:pk>/approve/', approve_course, name='approve_course'),
    path('pending-approvals/<int:pk>/reject/', reject_course, name='reject_course'),

    # Video & Asset Library
    path('assets/', AssetLibraryListView.as_view(), name='asset_library'),
    path('assets/upload/', AssetUploadView.as_view(), name='asset_upload'),
    path('assets/<int:pk>/delete/', AssetDeleteView.as_view(), name='asset_delete'),

    # Certificates
    path('certificates/', CertificateListView.as_view(), name='certificate_list'),
    path('certificates/create/', CertificateCreateView.as_view(), name='certificate_create'),
    path('certificates/<int:pk>/toggle-validity/', toggle_certificate_validity, name='toggle_certificate_validity'),
    path('verify-certificate/<str:certificate_id>/', verify_certificate_public, name='verify_certificate_public'),
]
