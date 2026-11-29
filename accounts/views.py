from django.shortcuts import render, redirect
from .forms import InstructorCreationForm, InstructorChangeForm, StudentCreationForm, StudentChangeForm, UserCreationForm, UserChangeForm
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import Group, Permission
from .models import CustomUser, Role

from django.http import JsonResponse
from django.contrib.auth import authenticate, login
from django.views.decorators.csrf import csrf_exempt
import json
import random
from django.db.models import Prefetch
from .models import CustomUser, Role, ModuleCategory, Module, RolePermission
# Admin Required Mixin
class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = '/'
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        if self.request.user.is_superuser:
            return True
        if hasattr(self.request.user, 'role') and self.request.user.role:
            role_name = self.request.user.role.name.lower()
            return 'admin' in role_name or 'manager' in role_name or 'head' in role_name
        return False

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return redirect('landing_page')
        messages.error(self.request, "Access Denied: You do not have permission to access that section.")
        return redirect('dashboard')

# USER CRUD VIEWS
# ==========================================
class UserListView(AdminRequiredMixin, ListView):
    model = CustomUser
    template_name = 'admin/users/user_list.html'
    context_object_name = 'users'
    queryset = CustomUser.objects.order_by('-id')

class UserCreateView(AdminRequiredMixin, SuccessMessageMixin, CreateView):
    model = CustomUser
    template_name = 'admin/users/user_form.html'
    form_class = UserCreationForm
    success_url = reverse_lazy('user_list')
    success_message = "User created successfully!"

    def form_valid(self, form):
        user = form.save(commit=False)
        user.initial_password = form.cleaned_data['password']
        user.set_password(form.cleaned_data['password'])
        user.save()
        # Auto-generate student_code after saving to use the auto-incremented ID
        user.student_code = f"STU{user.id:05d}"
        user.save()
        
        # Set self.object and return HttpResponseRedirect directly to avoid double save issues
        self.object = user
        messages.success(self.request, self.success_message)
        from django.http import HttpResponseRedirect
        return HttpResponseRedirect(self.get_success_url())

class UserUpdateView(AdminRequiredMixin, SuccessMessageMixin, UpdateView):
    model = CustomUser
    template_name = 'admin/users/user_form.html'
    form_class = UserChangeForm
    success_url = reverse_lazy('user_list')
    success_message = "User updated successfully!"

    def form_valid(self, form):
        user = form.save(commit=False)
        if not user.student_code:
            user.student_code = f"STU{user.id:05d}"
        user.save()
        
        self.object = user
        messages.success(self.request, self.success_message)
        from django.http import HttpResponseRedirect
        return HttpResponseRedirect(self.get_success_url())

class UserDeleteView(AdminRequiredMixin, DeleteView):
    model = CustomUser
    template_name = 'admin/users/user_confirm_delete.html'
    success_url = reverse_lazy('user_list')

    def form_valid(self, form):
        messages.success(self.request, "User deleted successfully!")
        return super().form_valid(form)


# ==========================================
# ROLE CRUD VIEWS
# ==========================================
class RoleListView(AdminRequiredMixin, ListView):
    model = Role
    template_name = 'admin/roles/role_list.html'
    context_object_name = 'roles'

    def get_queryset(self):
        from django.db.models import Count, Q
        return Role.objects.annotate(
            users_count=Count('users', distinct=True),
            active_permissions_count=Count(
                'permissions',
                filter=Q(permissions__can_create=True) | 
                       Q(permissions__can_read=True) | 
                       Q(permissions__can_update=True) | 
                       Q(permissions__can_delete=True),
                distinct=True
            )
        ).order_by('-id')

class RoleCreateView(AdminRequiredMixin, SuccessMessageMixin, CreateView):
    model = Role
    template_name = 'admin/roles/role_form.html'
    fields = ['name', 'description']
    success_url = reverse_lazy('role_list')
    success_message = "Role created successfully!"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = ModuleCategory.objects.prefetch_related('modules').order_by('order')
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        # Process permissions from POST data
        modules = Module.objects.all()
        for module in modules:
            can_create = self.request.POST.get(f'create_{module.id}') == 'on'
            can_read = self.request.POST.get(f'read_{module.id}') == 'on'
            can_update = self.request.POST.get(f'update_{module.id}') == 'on'
            can_delete = self.request.POST.get(f'delete_{module.id}') == 'on'
            
            if can_create or can_read or can_update or can_delete:
                RolePermission.objects.update_or_create(
                    role=self.object, 
                    module=module,
                    defaults={
                        'can_create': can_create,
                        'can_read': can_read,
                        'can_update': can_update,
                        'can_delete': can_delete
                    }
                )
            else:
                RolePermission.objects.filter(role=self.object, module=module).delete()
        return response

class RoleUpdateView(AdminRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Role
    template_name = 'admin/roles/role_form.html'
    fields = ['name', 'description']
    success_url = reverse_lazy('role_list')
    success_message = "Role updated successfully!"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Pre-fetch the role permissions and attach them to modules dynamically for the template
        categories = ModuleCategory.objects.prefetch_related('modules').order_by('order')
        
        for category in categories:
            for module in category.modules.all():
                try:
                    module.perm = RolePermission.objects.get(role=self.object, module=module)
                except RolePermission.DoesNotExist:
                    module.perm = None
                    
        context['categories'] = categories
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        # Process permissions from POST data
        modules = Module.objects.all()
        for module in modules:
            can_create = self.request.POST.get(f'create_{module.id}') == 'on'
            can_read = self.request.POST.get(f'read_{module.id}') == 'on'
            can_update = self.request.POST.get(f'update_{module.id}') == 'on'
            can_delete = self.request.POST.get(f'delete_{module.id}') == 'on'
            
            if can_create or can_read or can_update or can_delete:
                RolePermission.objects.update_or_create(
                    role=self.object, 
                    module=module,
                    defaults={
                        'can_create': can_create,
                        'can_read': can_read,
                        'can_update': can_update,
                        'can_delete': can_delete
                    }
                )
            else:
                RolePermission.objects.filter(role=self.object, module=module).delete()
        return response

class RoleDeleteView(AdminRequiredMixin, DeleteView):
    model = Role
    template_name = 'admin/roles/role_confirm_delete.html'
    success_url = reverse_lazy('role_list')
    
    def form_valid(self, form):
        role_name = self.object.name.lower()
        if role_name in ['superadmin', 'admin', 'administrator']:
            messages.error(self.request, f"The '{self.object.name}' role is system-protected and cannot be deleted.")
            return redirect('role_list')
            
        assigned_users_count = self.object.users.count()
        if assigned_users_count > 0:
            messages.error(
                self.request, 
                f"Cannot delete role '{self.object.name}' because {assigned_users_count} user(s) are currently assigned to it. Please re-assign them to another role first."
            )
            return redirect('role_list')
            
        messages.success(self.request, f"Role '{self.object.name}' deleted successfully!")
        return super().form_valid(form)


# ==========================================
# MODULE CRUD VIEWS
# ==========================================
class ModuleListView(AdminRequiredMixin, ListView):
    model = Module
    template_name = 'admin/modules/module_list.html'
    context_object_name = 'modules'
    queryset = Module.objects.select_related('category').order_by('-id')

class ModuleCreateView(AdminRequiredMixin, SuccessMessageMixin, CreateView):
    model = Module
    template_name = 'admin/modules/module_form.html'
    fields = ['category', 'name', 'icon', 'url_name', 'order']
    success_url = reverse_lazy('module_list')
    success_message = "Module created successfully!"

class ModuleUpdateView(AdminRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Module
    template_name = 'admin/modules/module_form.html'
    fields = ['category', 'name', 'icon', 'url_name', 'order']
    success_url = reverse_lazy('module_list')
    success_message = "Module updated successfully!"

class ModuleDeleteView(AdminRequiredMixin, DeleteView):
    model = Module
    template_name = 'admin/modules/module_confirm_delete.html'
    success_url = reverse_lazy('module_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Module deleted successfully!")
        return super().form_valid(form)

# ==========================================
# MODULE CATEGORY CRUD VIEWS
# ==========================================
class ModuleCategoryListView(AdminRequiredMixin, ListView):
    model = ModuleCategory
    template_name = 'admin/module_categories/module_category_list.html'
    context_object_name = 'categories'
    queryset = ModuleCategory.objects.order_by('order')

class ModuleCategoryCreateView(AdminRequiredMixin, SuccessMessageMixin, CreateView):
    model = ModuleCategory
    template_name = 'admin/module_categories/module_category_form.html'
    fields = ['name', 'order']
    success_url = reverse_lazy('module_category_list')
    success_message = "Module Category created successfully!"

class ModuleCategoryUpdateView(AdminRequiredMixin, SuccessMessageMixin, UpdateView):
    model = ModuleCategory
    template_name = 'admin/module_categories/module_category_form.html'
    fields = ['name', 'order']
    success_url = reverse_lazy('module_category_list')
    success_message = "Module Category updated successfully!"

class ModuleCategoryDeleteView(AdminRequiredMixin, DeleteView):
    model = ModuleCategory
    template_name = 'admin/module_categories/module_category_confirm_delete.html'
    success_url = reverse_lazy('module_category_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Module Category deleted successfully!")
        return super().form_valid(form)


# ==========================================
# API ENDPOINTS FOR FRONTEND MODALS
# ==========================================
@csrf_exempt
def api_signup(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            email = data.get('email', '').strip()
            phone = data.get('phone', '').strip()
            password = data.get('password', '')
            first_name = data.get('first_name', '').strip()
            last_name = data.get('last_name', '').strip()

            import re
            
            if not email or not re.match(r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$', email):
                return JsonResponse({'status': 'error', 'message': 'Invalid email format.'})
            
            if not phone or not re.match(r'^\d{10}$', phone):
                return JsonResponse({'status': 'error', 'message': 'Phone number must be 10 digits.'})
                
            if not password or not re.match(r'^(?=.*\d)(?=.*[a-z])(?=.*[A-Z])(?=.*[\W_]).{8,}$', password):
                return JsonResponse({'status': 'error', 'message': 'Password must be at least 8 characters long, with 1 uppercase, 1 lowercase, 1 number, and 1 special character.'})

            if CustomUser.objects.filter(email=email).exists():
                return JsonResponse({'status': 'error', 'message': 'Email already exists.'})
            if CustomUser.objects.filter(phone_number=phone).exists():
                return JsonResponse({'status': 'error', 'message': 'Phone number already exists.'})

            student_role, _ = Role.objects.get_or_create(name='student')
            user = CustomUser.objects.create_user(
                username=email,
                email=email,
                phone_number=phone,
                password=password,
                initial_password=password,
                first_name=first_name,
                last_name=last_name,
                role=student_role
            )
            return JsonResponse({'status': 'success', 'message': 'Registration successful!'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    return JsonResponse({'status': 'error', 'message': 'Invalid request'})


@csrf_exempt
def api_send_otp(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            email = data.get('email')
            password = data.get('password')
            
            if not CustomUser.objects.filter(email=email).exists():
                return JsonResponse({'status': 'error', 'message': 'User not found. Please register first.'})
            
            user = authenticate(username=email, password=password)
            if user is None:
                return JsonResponse({'status': 'error', 'message': 'Incorrect password.'})
                
            otp = str(random.randint(100000, 999999))
            user.otp = otp
            user.save()
            
            # Print OTP in terminal for testing
            print(f"\n======================================")
            print(f" OTP for {user.email} is: {otp} ")
            print(f"======================================\n")

            # Dispatch OTP via Email and SMS
            from django.template.loader import render_to_string
            from automation.services import NotificationDispatcher
            otp_message = f"Your NextGen LMS login OTP is {otp}. Do not share it with anyone."
            otp_html = render_to_string('emails/otp_email.html', {'user': user, 'otp': otp})
            if user.email:
                NotificationDispatcher.send_email(user.email, "NextGen LMS Login OTP", otp_message, html_message=otp_html)
            phone = getattr(user, 'phone', '') or getattr(user, 'mobile', '')
            if phone:
                NotificationDispatcher.send_sms(phone, otp_message)

            return JsonResponse({'status': 'success', 'message': 'OTP sent successfully to your registered device.'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    return JsonResponse({'status': 'error', 'message': 'Invalid request'})


@csrf_exempt
def api_verify_login(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            email = data.get('email')
            otp = data.get('otp')
            
            user = CustomUser.objects.get(email=email)
            if user.otp == otp:
                user.is_phone_verified = True
                user.otp = None 
                user.save()
                
                login(request, user)
                return JsonResponse({'status': 'success', 'message': 'Logged in successfully!'})
            else:
                return JsonResponse({'status': 'error', 'message': 'Invalid OTP.'})
        except CustomUser.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'User not found.'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    return JsonResponse({'status': 'error', 'message': 'Invalid request'})


# ==========================================
# API CRUD FOR ROLES AND PERMISSIONS
# ==========================================

@csrf_exempt
def api_get_roles(request):
    """Fetch all roles"""
    if request.method == 'GET':
        roles = Role.objects.all().values('id', 'name', 'description')
        return JsonResponse({'status': 'success', 'data': list(roles)})
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'})

@csrf_exempt
def api_create_role(request):
    """Create a new role"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            name = data.get('name')
            description = data.get('description', '')
            
            if Role.objects.filter(name__iexact=name).exists():
                return JsonResponse({'status': 'error', 'message': 'Role with this name already exists'})
                
            role = Role.objects.create(name=name, description=description)
            return JsonResponse({'status': 'success', 'message': 'Role created successfully', 'data': {'id': role.id, 'name': role.name}})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'})

@csrf_exempt
def api_update_role(request, role_id):
    """Update a role's basic info"""
    if request.method == 'PUT' or request.method == 'POST':
        try:
            data = json.loads(request.body)
            role = Role.objects.get(id=role_id)
            
            name = data.get('name')
            if name:
                if Role.objects.filter(name__iexact=name).exclude(id=role_id).exists():
                    return JsonResponse({'status': 'error', 'message': 'Another role with this name already exists'})
                role.name = name
                
            if 'description' in data:
                role.description = data.get('description')
                
            role.save()
            return JsonResponse({'status': 'success', 'message': 'Role updated successfully'})
        except Role.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Role not found'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'})

@csrf_exempt
def api_delete_role(request, role_id):
    """Delete a role"""
    if request.method == 'DELETE' or request.method == 'POST':
        try:
            role = Role.objects.get(id=role_id)
            role_name = role.name.lower()
            if role_name in ['superadmin', 'admin', 'administrator']:
                return JsonResponse({'status': 'error', 'message': f"The '{role.name}' role is system-protected and cannot be deleted."})
                
            assigned_users_count = role.users.count()
            if assigned_users_count > 0:
                return JsonResponse({
                    'status': 'error', 
                    'message': f"Cannot delete role '{role.name}' because {assigned_users_count} user(s) are currently assigned to it. Please re-assign them first."
                })
                
            role.delete()
            return JsonResponse({'status': 'success', 'message': 'Role deleted successfully'})
        except Role.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Role not found'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'})

@csrf_exempt
def api_get_role_permissions(request, role_id):
    """Fetch all permissions for a specific role, grouped by Category"""
    if request.method == 'GET':
        try:
            role = Role.objects.get(id=role_id)
            
            categories = ModuleCategory.objects.prefetch_related(
                Prefetch(
                    'modules',
                    queryset=Module.objects.prefetch_related(
                        Prefetch(
                            'role_permissions',
                            queryset=RolePermission.objects.filter(role=role),
                            to_attr='current_permission'
                        )
                    )
                )
            ).order_by('order')

            result = []
            for category in categories:
                cat_data = {
                    'category_id': category.id,
                    'category_name': category.name,
                    'modules': []
                }
                for module in category.modules.all():
                    perm = module.current_permission[0] if module.current_permission else None
                    
                    mod_data = {
                        'module_id': module.id,
                        'module_name': module.name,
                        'permissions': {
                            'permission_id': perm.id if perm else None,
                            'can_create': perm.can_create if perm else False,
                            'can_read': perm.can_read if perm else False,
                            'can_update': perm.can_update if perm else False,
                            'can_delete': perm.can_delete if perm else False,
                            'can_do_all': perm.can_do_all if perm else False,
                        }
                    }
                    cat_data['modules'].append(mod_data)
                result.append(cat_data)
                
            return JsonResponse({'status': 'success', 'role': role.name, 'data': result})
        except Role.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Role not found'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'})

@csrf_exempt
def api_update_role_permissions(request, role_id):
    """
    Update multiple permissions for a role at once.
    """
    if request.method == 'PUT' or request.method == 'POST':
        try:
            role = Role.objects.get(id=role_id)
            data = json.loads(request.body)
            permissions_data = data.get('permissions', [])
            
            for perm in permissions_data:
                module_id = perm.get('module_id')
                RolePermission.objects.filter(role=role, module_id=module_id).update(
                    can_create=perm.get('can_create', False),
                    can_read=perm.get('can_read', False),
                    can_update=perm.get('can_update', False),
                    can_delete=perm.get('can_delete', False)
                )
                
            return JsonResponse({'status': 'success', 'message': 'Permissions updated successfully'})
        except Role.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Role not found'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'})
# --- Instructor Management ---

class InstructorListView(AdminRequiredMixin, ListView):
    model = CustomUser
    template_name = 'admin/instructors/instructor_list.html'
    context_object_name = 'instructors'

    def get_queryset(self):
        return CustomUser.objects.filter(role__name__icontains='instructor').order_by('-id')

class InstructorCreateView(AdminRequiredMixin, SuccessMessageMixin, CreateView):
    model = CustomUser
    form_class = InstructorCreationForm
    template_name = 'admin/instructors/instructor_form.html'
    success_url = reverse_lazy('instructor_list')
    success_message = "Instructor created successfully!"

    def form_valid(self, form):
        user = form.save(commit=False)
        user.initial_password = form.cleaned_data['password']
        user.set_password(form.cleaned_data['password'])
        # Set role to Instructor
        instructor_role, _ = Role.objects.get_or_create(name='Instructor')
        user.role = instructor_role
        user.save()
        user.student_code = f"INS{user.id:05d}"
        user.save()
        return super().form_valid(form)

class InstructorUpdateView(AdminRequiredMixin, SuccessMessageMixin, UpdateView):
    model = CustomUser
    form_class = InstructorChangeForm
    template_name = 'admin/instructors/instructor_form.html'
    success_url = reverse_lazy('instructor_list')
    success_message = "Instructor updated successfully!"

class InstructorDeleteView(AdminRequiredMixin, SuccessMessageMixin, DeleteView):
    model = CustomUser
    template_name = 'admin/instructors/instructor_confirm_delete.html'
    success_url = reverse_lazy('instructor_list')
    success_message = "Instructor deleted successfully!"


# --- Student Management ---

class StudentListView(AdminRequiredMixin, ListView):
    model = CustomUser
    template_name = 'admin/students/student_list.html'
    context_object_name = 'students'

    def get_queryset(self):
        return CustomUser.objects.filter(role__name__icontains='student').order_by('-id')

class StudentCreateView(AdminRequiredMixin, SuccessMessageMixin, CreateView):
    model = CustomUser
    form_class = StudentCreationForm
    template_name = 'admin/students/student_form.html'
    success_url = reverse_lazy('student_list')
    success_message = "Student created successfully!"

    def form_valid(self, form):
        user = form.save(commit=False)
        user.initial_password = form.cleaned_data['password']
        user.set_password(form.cleaned_data['password'])
        # Set role to Student
        student_role, _ = Role.objects.get_or_create(name='Student')
        user.role = student_role
        user.save()
        user.student_code = f"STU{user.id:05d}"
        user.save()
        return super().form_valid(form)

class StudentUpdateView(AdminRequiredMixin, SuccessMessageMixin, UpdateView):
    model = CustomUser
    form_class = StudentChangeForm
    template_name = 'admin/students/student_form.html'
    success_url = reverse_lazy('student_list')
    success_message = "Student updated successfully!"

class StudentDeleteView(AdminRequiredMixin, SuccessMessageMixin, DeleteView):
    model = CustomUser
    template_name = 'admin/students/student_confirm_delete.html'
    success_url = reverse_lazy('student_list')
    success_message = "Student deleted successfully!"



from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404

@login_required
def admin_impersonate_user(request, pk):
    role_name = request.user.role.name.lower() if hasattr(request.user, 'role') and request.user.role else ''
    if not (request.user.is_superuser or any(r in role_name for r in ['admin', 'superadmin'])):
        messages.error(request, "Access Denied: Only Admins can directly log in as another user.")
        return redirect('dashboard')

    target_user = get_object_or_404(CustomUser, pk=pk)
    request.session['impersonator_id'] = request.user.id
    login(request, target_user, backend='django.contrib.auth.backends.ModelBackend')
    messages.success(request, f"Logged in directly as {target_user.email}.")
    return redirect('dashboard')


@login_required
def admin_stop_impersonate(request):
    impersonator_id = request.session.pop('impersonator_id', None)
    if impersonator_id:
        admin_user = get_object_or_404(CustomUser, pk=impersonator_id)
        login(request, admin_user, backend='django.contrib.auth.backends.ModelBackend')
        messages.success(request, f"Returned to Admin account ({admin_user.email}).")
    return redirect('dashboard')
