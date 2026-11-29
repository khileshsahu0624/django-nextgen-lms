# NextGen LMS — Learning Management System with Multi-Channel Automation

A full-stack Learning Management System (LMS) built with **Python, Django, Django REST Framework (DRF), and MySQL**, featuring course management, student enrollment, progress tracking, secure payment gateway integration for automated fee collection & invoicing, and a multi-channel automated reminder engine (WhatsApp, SMS, and SMTP Email).

## ✨ Key Features

- **Course Management & Progress Tracking**: Structured courses, sections, lessons, downloadable resources, media assets, and automated certificate generation.
- **Student Enrollment & RBAC**: Role-Based Access Control (Students, Instructors, Admin Staff) with custom user model and passwordless OTP authentication.
- **Payment Gateway & Automated Invoicing**: Secure fee collection workflow with automated invoice generation and payment status tracking.
- **Multi-Channel Automated Reminder Engine**: Scheduled class and fee alerts delivered via **WhatsApp, SMS, and SMTP Email** APIs.
- **RESTful APIs (DRF & JWT)**: Token-authenticated endpoints with OpenAPI/Swagger documentation (`drf-spectacular`).
- **Enterprise Admin Dashboard**: Production-grade SaaS admin panel with Chart.js analytics, responsive sidebar, and data tables.
- **Modern UI/UX**: Glassmorphism frontend design with modular HTML5, CSS3, and Vanilla JS.

## 🛠 Tech Stack

- **Backend:** Python, Django 4.2+, Django REST Framework (DRF), SimpleJWT
- **Database:** MySQL (`mysqlclient` / `PyMySQL`)
- **APIs & Automation:** WhatsApp API, SMS API, SMTP Email, Payment Gateway
- **Frontend:** HTML5, CSS3, Vanilla JavaScript, Chart.js, FontAwesome

## 📁 Project Structure

- `accounts/` — Custom user authentication, OTP verification, RBAC permissions, and user management views.
- `courses/` — Course categories, courses, sections, lessons, resources, media assets, and certificates.
- `students/` — Student profiles, enrollment, and progress tracking.
- `website/` — Public-facing LMS pages, course catalog, and UI routing.
- `student_project/` — Core Django settings, URL routing, and WSGI/ASGI configuration.
- `templates/` — Frontend (`user/`) and admin dashboard (`admin/`) HTML templates.

## 🚀 Quick Start Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/khileshsahu0624/django-nextgen-lms.git
   cd django-nextgen-lms
   ```

2. **Set up Virtual Environment:**
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # On Windows (Git Bash)
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Database Setup (MySQL):**
   - Ensure MySQL is running and a database named `student_db` exists.
   - Configure your environment variables (`.env`) for MySQL, SMTP, Payment Gateway, and WhatsApp/SMS APIs.
   - Run migrations:
     ```bash
     python manage.py makemigrations
     python manage.py migrate
     ```

5. **Run the Development Server:**
   ```bash
   python manage.py runserver
   ```
   Navigate to `http://127.0.0.1:8000/` in your browser.
