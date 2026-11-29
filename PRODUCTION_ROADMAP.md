# NextGen LMS — Production Roadmap (Core to Advanced)

A daily implementation checklist to take **NextGen LMS** from core features to a full production-grade Learning Management System.

---

## 1. Core Level (Foundation)
- [x] **Auth & RBAC**: Custom User Model, OTP Authentication, Roles (Admin, Instructor, Student, Staff)
- [x] **Course & Curriculum Builder**: Categories, Tags, Courses, Sections, Lessons, Media Assets
- [x] **Course Audit & Availability**: `created_by`, `updated_by`, `created_at`, `updated_at`, `is_active` (Enable/Disable), Course Detail & Assigned Students view
- [x] **Student Enrollment & Progress Tracking**: `Enrollment` & `LessonProgress` with automatic completion % calculation
- [ ] **Student My-Courses & Resume Player**: Dedicated student portal to resume last watched lesson

---

## 2. Intermediate Level (Operations & Monetization)
- [x] **Payment Gateway & Automated Invoicing**: Razorpay Test API integration, HMAC-SHA256 verification, auto-generated `Invoice`
- [ ] **Coupons & Refunds**: Discount codes, validity dates, and refund tracking
- [x] **Certificates**: Auto-generated certificates + public verification page
- [x] **Multi-Channel Reminder Engine**: Scheduled class & fee alerts via WhatsApp, SMS, SMTP Email + `NotificationLog`
- [ ] **Quizzes & Assignments**: MCQs, timer, auto-grading, pass/fail threshold, and assignment submissions

---

## 3. Advanced Level (Scale, Engagement & Security)
- [ ] **Live Classes & Attendance**: Zoom / Google Meet / WebRTC integration + automated attendance tracking
- [ ] **Background Workers & Caching**: Celery + Redis for async WhatsApp/SMS/Email dispatch and API caching
- [ ] **Video Security**: Signed URLs / HLS streaming (AWS S3 + CloudFront) to prevent unauthorized downloads
- [ ] **Analytics & Reporting**: Revenue charts, student drop-off analytics, CSV/Excel exports
- [ ] **Production DevOps**: Docker, Gunicorn + Nginx, API rate limiting, automated DB backups, and CI/CD
