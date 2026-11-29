import os
import django
from datetime import date, timedelta
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_project.settings')
django.setup()

from django.utils import timezone
from accounts.models import CustomUser, Role, ModuleCategory, Module, RolePermission
from courses.models import CourseCategory, CourseTag, Course, CourseSection, Lesson
from students.models import Student


def seed_roles():
    roles = {}
    for role_name in ["Super Admin", "Admin", "Instructor", "Student"]:
        role, _ = Role.objects.get_or_create(
            name=role_name,
            defaults={"description": f"Default {role_name} Role"},
        )
        roles[role_name] = role
    print(f"Seeded {len(roles)} roles.")
    return roles


def seed_admins(super_admin_role, admin_role):
    admins_data = [
        {
            "email": "superadmin@nextgenlms.com",
            "phone_number": "9800000001",
            "first_name": "Super",
            "last_name": "Admin",
            "role": super_admin_role,
            "is_superuser": True,
            "is_staff": True,
        },
        {
            "email": "admin@nextgenlms.com",
            "phone_number": "9800000002",
            "first_name": "System",
            "last_name": "Admin",
            "role": admin_role,
            "is_superuser": False,
            "is_staff": True,
        },
    ]

    for data in admins_data:
        user, created = CustomUser.objects.get_or_create(
            email=data["email"],
            defaults={
                "username": data["email"],
                "phone_number": data["phone_number"],
                "first_name": data["first_name"],
                "last_name": data["last_name"],
                "role": data["role"],
                "is_superuser": data["is_superuser"],
                "is_staff": data["is_staff"],
                "is_phone_verified": True,
                "initial_password": "Password@123",
            },
        )
        if created:
            user.set_password("Password@123")
            user.save()

    print(f"Seeded {len(admins_data)} admins (Super Admin & Admin).")


def seed_instructors(instructor_role):
    instructors_data = [
        {
            "email": "ananya.sharma@nextgenlms.com",
            "phone_number": "9810000001",
            "first_name": "Ananya",
            "last_name": "Sharma",
            "gender": "F",
            "city": "Bengaluru",
            "state": "Karnataka",
            "country": "India",
            "qualification": "M.Tech in Computer Science, IISc",
            "bio": "Senior Python & Django architect with 10+ years of industry experience.",
        },
        {
            "email": "rahul.verma@nextgenlms.com",
            "phone_number": "9810000002",
            "first_name": "Rahul",
            "last_name": "Verma",
            "gender": "M",
            "city": "Pune",
            "state": "Maharashtra",
            "country": "India",
            "qualification": "Ph.D. in Data Science",
            "bio": "Machine Learning researcher and educator focused on practical AI.",
        },
        {
            "email": "priya.nair@nextgenlms.com",
            "phone_number": "9810000003",
            "first_name": "Priya",
            "last_name": "Nair",
            "gender": "F",
            "city": "Kochi",
            "state": "Kerala",
            "country": "India",
            "qualification": "B.Des, IIT Bombay",
            "bio": "Product designer teaching UI/UX systems, Figma, and frontend craft.",
        },
    ]

    instructors = []
    for data in instructors_data:
        user, created = CustomUser.objects.get_or_create(
            email=data["email"],
            defaults={
                "username": data["email"],
                "phone_number": data["phone_number"],
                "first_name": data["first_name"],
                "last_name": data["last_name"],
                "gender": data["gender"],
                "city": data["city"],
                "state": data["state"],
                "country": data["country"],
                "qualification": data["qualification"],
                "bio": data["bio"],
                "role": instructor_role,
                "is_staff": True,
                "is_phone_verified": True,
                "initial_password": "Password@123",
            },
        )
        if created:
            user.set_password("Password@123")
            user.save()
        instructors.append(user)

    print(f"Seeded {len(instructors)} instructors.")
    return instructors


def seed_students(student_role):
    students_data = [
        {
            "email": "aarav.patel@student.nextgenlms.com",
            "phone_number": "9820000001",
            "first_name": "Aarav",
            "last_name": "Patel",
            "gender": "M",
            "student_code": "STU-2026-001",
            "course": "Full Stack Python & Django",
            "batch": "Batch A - Morning",
            "city": "Ahmedabad",
            "age": 21,
            "address": "12 SG Highway, Ahmedabad, Gujarat",
            "enrollment_status": "enrolled",
            "payment_status": "paid",
            "payment_amount": Decimal("4999.00"),
        },
        {
            "email": "meera.iyer@student.nextgenlms.com",
            "phone_number": "9820000002",
            "first_name": "Meera",
            "last_name": "Iyer",
            "gender": "F",
            "student_code": "STU-2026-002",
            "course": "Applied Machine Learning",
            "batch": "Batch B - Evening",
            "city": "Chennai",
            "age": 22,
            "address": "45 Adyar Main Road, Chennai, Tamil Nadu",
            "enrollment_status": "enrolled",
            "payment_status": "paid",
            "payment_amount": Decimal("6499.00"),
        },
        {
            "email": "kabir.singh@student.nextgenlms.com",
            "phone_number": "9820000003",
            "first_name": "Kabir",
            "last_name": "Singh",
            "gender": "M",
            "student_code": "STU-2026-003",
            "course": "UI/UX Design Foundations",
            "batch": "Batch A - Weekend",
            "city": "New Delhi",
            "age": 20,
            "address": "88 Saket, New Delhi",
            "enrollment_status": "pending",
            "payment_status": "partial",
            "payment_amount": Decimal("1999.00"),
        },
        {
            "email": "sneha.kulkarni@student.nextgenlms.com",
            "phone_number": "9820000004",
            "first_name": "Sneha",
            "last_name": "Kulkarni",
            "gender": "F",
            "student_code": "STU-2026-004",
            "course": "Full Stack Python & Django",
            "batch": "Batch A - Morning",
            "city": "Pune",
            "age": 23,
            "address": "21 Kothrud, Pune, Maharashtra",
            "enrollment_status": "enrolled",
            "payment_status": "paid",
            "payment_amount": Decimal("4999.00"),
        },
        {
            "email": "rohan.das@student.nextgenlms.com",
            "phone_number": "9820000005",
            "first_name": "Rohan",
            "last_name": "Das",
            "gender": "M",
            "student_code": "STU-2026-005",
            "course": "Docker & Cloud Deployment",
            "batch": "Batch C - Evening",
            "city": "Kolkata",
            "age": 24,
            "address": "14 Salt Lake Sector V, Kolkata, West Bengal",
            "enrollment_status": "graduated",
            "payment_status": "paid",
            "payment_amount": Decimal("3999.00"),
        },
    ]

    for idx, data in enumerate(students_data, start=1):
        user, created = CustomUser.objects.get_or_create(
            email=data["email"],
            defaults={
                "username": data["email"],
                "phone_number": data["phone_number"],
                "first_name": data["first_name"],
                "last_name": data["last_name"],
                "gender": data["gender"],
                "student_code": data["student_code"],
                "course": data["course"],
                "batch": data["batch"],
                "city": data["city"],
                "address": data["address"],
                "admission_date": date.today() - timedelta(days=30 * idx),
                "enrollment_status": data["enrollment_status"],
                "payment_status": data["payment_status"],
                "payment_amount": data["payment_amount"],
                "payment_date": date.today() - timedelta(days=25 * idx),
                "role": student_role,
                "is_phone_verified": True,
                "initial_password": "Password@123",
            },
        )
        if created:
            user.set_password("Password@123")
            user.save()

        Student.objects.get_or_create(
            email=data["email"],
            defaults={
                "name": f"{data['first_name']} {data['last_name']}",
                "phone": data["phone_number"],
                "course": data["course"],
                "age": data["age"],
                "address": data["address"],
            },
        )

    print(f"Seeded {len(students_data)} students (CustomUser & Student).")


def seed_courses(instructors):
    category_names = [
        "Web Development",
        "Data Science & AI",
        "UI/UX Design",
        "Cloud & DevOps",
    ]
    categories = {}
    for name in category_names:
        cat, _ = CourseCategory.objects.get_or_create(name=name)
        categories[name] = cat

    tag_names = ["Python", "Django", "Machine Learning", "Figma", "Docker", "REST API"]
    tags = {}
    for name in tag_names:
        tag, _ = CourseTag.objects.get_or_create(name=name)
        tags[name] = tag

    now = timezone.now()
    courses_data = [
        {
            "course_code": "CRS-PY-101",
            "course_title": "Full Stack Python & Django",
            "category": categories["Web Development"],
            "instructor": instructors[0],
            "tags": [tags["Python"], tags["Django"], tags["REST API"]],
            "course_level": "beginner",
            "course_duration_minutes": 720,
            "course_price": Decimal("6999.00"),
            "course_discount_price": Decimal("4999.00"),
            "course_is_free": False,
            "course_status": "published",
            "course_short_description": "Build production-ready web apps with Python, Django, and REST APIs.",
            "sections": [
                (
                    "Module 1: Python & Environment Setup",
                    [
                        ("Installing Python & Virtual Environments", "video", 20, True),
                        ("Python Data Structures Refresher", "text", 25, False),
                    ],
                ),
                (
                    "Module 2: Django Models & Views",
                    [
                        ("Understanding Django ORM", "video", 40, False),
                        ("Class-Based Views & Templates", "video", 45, False),
                    ],
                ),
            ],
        },
        {
            "course_code": "CRS-AI-201",
            "course_title": "Applied Machine Learning",
            "category": categories["Data Science & AI"],
            "instructor": instructors[1],
            "tags": [tags["Python"], tags["Machine Learning"]],
            "course_level": "intermediate",
            "course_duration_minutes": 900,
            "course_price": Decimal("8999.00"),
            "course_discount_price": Decimal("6499.00"),
            "course_is_free": False,
            "course_status": "published",
            "course_short_description": "Hands-on supervised and unsupervised ML with scikit-learn.",
            "sections": [
                (
                    "Module 1: Data Preprocessing",
                    [
                        ("Cleaning & Feature Scaling", "video", 30, True),
                        ("Train-Test Split & Cross Validation", "document", 20, False),
                    ],
                ),
                (
                    "Module 2: Regression & Classification",
                    [
                        ("Linear & Logistic Regression", "video", 50, False),
                        ("Module Assessment Quiz", "quiz", 15, False),
                    ],
                ),
            ],
        },
        {
            "course_code": "CRS-UX-105",
            "course_title": "UI/UX Design Foundations",
            "category": categories["UI/UX Design"],
            "instructor": instructors[2],
            "tags": [tags["Figma"]],
            "course_level": "all_levels",
            "course_duration_minutes": 480,
            "course_price": Decimal("3999.00"),
            "course_discount_price": Decimal("2999.00"),
            "course_is_free": False,
            "course_status": "published",
            "course_short_description": "Master wireframing, design systems, and prototyping in Figma.",
            "sections": [
                (
                    "Module 1: Design Thinking",
                    [
                        ("User Research & Personas", "video", 25, True),
                        ("Information Architecture", "text", 20, False),
                    ],
                ),
            ],
        },
        {
            "course_code": "CRS-DO-301",
            "course_title": "Docker & Cloud Deployment",
            "category": categories["Cloud & DevOps"],
            "instructor": instructors[0],
            "tags": [tags["Docker"], tags["Python"]],
            "course_level": "intermediate",
            "course_duration_minutes": 360,
            "course_price": Decimal("0.00"),
            "course_discount_price": None,
            "course_is_free": True,
            "course_status": "published",
            "course_short_description": "Containerize Django applications and deploy them to the cloud.",
            "sections": [
                (
                    "Module 1: Containers Basics",
                    [
                        ("Images, Containers & Dockerfiles", "video", 35, True),
                        ("Docker Compose for Multi-Service Apps", "video", 40, False),
                    ],
                ),
            ],
        },
    ]

    for c_data in courses_data:
        course, created = Course.objects.get_or_create(
            course_code=c_data["course_code"],
            defaults={
                "course_title": c_data["course_title"],
                "course_category": c_data["category"],
                "course_instructor": c_data["instructor"],
                "course_level": c_data["course_level"],
                "course_duration_minutes": c_data["course_duration_minutes"],
                "course_price": c_data["course_price"],
                "course_discount_price": c_data["course_discount_price"],
                "course_is_free": c_data["course_is_free"],
                "course_status": c_data["course_status"],
                "course_visibility": "public",
                "course_short_description": c_data["course_short_description"],
                "course_description": c_data["course_short_description"],
                "course_enrollment_start_date": now,
                "course_enrollment_end_date": now + timedelta(days=90),
                "course_access_duration_days": 365,
            },
        )
        course.course_tags.set(c_data["tags"])

        for s_order, (sec_title, lessons) in enumerate(c_data["sections"], start=1):
            section, _ = CourseSection.objects.get_or_create(
                course=course,
                title=sec_title,
                defaults={"order": s_order, "is_active": True},
            )
            for l_order, (l_title, l_type, l_dur, is_preview) in enumerate(lessons, start=1):
                Lesson.objects.get_or_create(
                    section=section,
                    title=l_title,
                    defaults={
                        "lesson_type": l_type,
                        "duration_minutes": l_dur,
                        "order": l_order,
                        "is_free_preview": is_preview,
                        "is_active": True,
                        "content": f"Dummy lesson content for {l_title}." if l_type == "text" else None,
                    },
                )

    print(f"Seeded {len(courses_data)} courses with sections and lessons.")


def seed_modules_and_permissions(roles):
    categories_data = [
        ("Core", 1, [
            ("Dashboard Overview", "fa-solid fa-gauge-high", "admin_dashboard", 1),
            ("Instructor Dashboard", "fa-solid fa-chalkboard-user", "instructor_dashboard", 2),
            ("Student Dashboard", "fa-solid fa-user-graduate", "student_dashboard", 3),
        ]),
        ("Users & Roles", 2, [
            ("Students", "fa-solid fa-user-graduate", "student_list", 1),
            ("Instructors", "fa-solid fa-chalkboard-user", "instructor_list", 2),
            ("Roles & Permissions", "fa-solid fa-user-shield", "role_list", 3),
        ]),
        ("Academic & Content", 3, [
            ("All Courses", "fa-solid fa-book-open", "course_list", 1),
            ("Categories & Tags", "fa-solid fa-tags", "category_list", 2),
            ("Pending Approvals", "fa-solid fa-clock", "pending_approvals", 3),
            ("Video & Asset Library", "fa-solid fa-photo-film", "asset_library", 4),
            ("Certificates", "fa-solid fa-certificate", "certificate_list", 5),
        ]),
        ("Sales & Finance", 4, [
            ("Transactions", "fa-solid fa-receipt", None, 1),
            ("Instructor Payouts", "fa-solid fa-money-bill-transfer", None, 2),
            ("Coupons & Discounts", "fa-solid fa-ticket", None, 3),
        ]),
        ("Engagement", 5, [
            ("Announcements", "fa-solid fa-bullhorn", None, 1),
            ("Q&A / Discussions", "fa-solid fa-comments", None, 2),
            ("Reviews & Ratings", "fa-solid fa-star", None, 3),
        ]),
        ("System & Settings", 6, [
            ("Advanced Reports", "fa-solid fa-chart-line", None, 1),
            ("Payment Gateways", "fa-solid fa-credit-card", None, 2),
            ("Platform Settings", "fa-solid fa-gear", None, 3),
        ]),
    ]

    all_modules = []
    for cat_name, cat_order, modules_list in categories_data:
        category, _ = ModuleCategory.objects.update_or_create(
            name=cat_name,
            defaults={"order": cat_order},
        )
        for mod_name, icon, url_name, mod_order in modules_list:
            module, _ = Module.objects.update_or_create(
                category=category,
                name=mod_name,
                defaults={"icon": icon, "url_name": url_name, "order": mod_order},
            )
            all_modules.append(module)

    # Grant full permissions to Super Admin & Admin
    for role_key in ["Super Admin", "Admin"]:
        role = roles[role_key]
        for module in all_modules:
            RolePermission.objects.update_or_create(
                role=role,
                module=module,
                defaults={
                    "can_create": True,
                    "can_read": True,
                    "can_update": True,
                    "can_delete": True,
                },
            )

    # Grant Academic & Core permissions to Instructor
    instructor_role = roles["Instructor"]
    for module in all_modules:
        if module.category.name in ["Core", "Academic & Content", "Engagement"]:
            RolePermission.objects.update_or_create(
                role=instructor_role,
                module=module,
                defaults={
                    "can_create": True,
                    "can_read": True,
                    "can_update": True,
                    "can_delete": False,
                },
            )

    print(f"Seeded {len(categories_data)} module categories, {len(all_modules)} modules, and role permissions.")


def seed():
    print("Starting dummy data seeder...")
    roles = seed_roles()
    seed_modules_and_permissions(roles)
    seed_admins(roles["Super Admin"], roles["Admin"])
    instructors = seed_instructors(roles["Instructor"])
    seed_students(roles["Student"])
    seed_courses(instructors)
    print("Dummy data seeding complete!")


if __name__ == "__main__":
    seed()
