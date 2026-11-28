from django import forms
from .models import CustomUser
from datetime import date, timedelta
from django.core.exceptions import ValidationError

def validate_dob(value):
    if not value:
        return
    today = date.today()
    if value.year < 1920:
        raise ValidationError("Year must be 1920 or later.")
    if value > today:
        raise ValidationError("Date of birth cannot be in the future.")
    # Must be at least 3 years old
    min_birth_date = today.replace(year=today.year - 3)
    if value > min_birth_date:
        raise ValidationError("Age must be at least 3 years.")

def validate_realistic_date(value, field_name="Date"):
    if not value:
        return
    today = date.today()
    if value.year < 2000:
        raise ValidationError(f"{field_name} year must be 2000 or later.")
    # Allow at most 1 year in future for admissions
    max_date = today.replace(year=today.year + 2)
    if value > max_date:
        raise ValidationError(f"{field_name} cannot be more than 2 years in the future.")

class DateValidationMixin:
    def clean_dob(self):
        dob = self.cleaned_data.get('dob')
        if dob:
            validate_dob(dob)
        return dob

    def clean_admission_date(self):
        admission_date = self.cleaned_data.get('admission_date')
        if admission_date:
            validate_realistic_date(admission_date, "Admission date")
        return admission_date

    def clean_payment_date(self):
        payment_date = self.cleaned_data.get('payment_date')
        if payment_date:
            if payment_date.year < 2000:
                raise ValidationError("Payment date year must be 2000 or later.")
            if payment_date > date.today():
                raise ValidationError("Payment date cannot be in the future.")
        return payment_date

class InstructorCreationForm(DateValidationMixin, forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'custom-input', 'style': 'padding-right: 35px;'}), required=True, label="Password")
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'custom-input', 'style': 'padding-right: 35px;'}), required=True, label="Confirm Password")

    class Meta:
        model = CustomUser
        fields = [
            'first_name', 'last_name', 'email', 'phone_number',
            'profile_photo', 'gender', 'dob', 'address', 'city', 'state', 'country', 'pincode',
            'bio', 'qualification', 'linkedin_link', 'facebook_link', 'twitter_link', 'is_active',
            'course', 'batch', 'admission_date', 
            'payment_amount', 'payment_date'
        ]

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Password and Confirm Password do not match.")
        
        return cleaned_data

class InstructorChangeForm(DateValidationMixin, forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = [
            'first_name', 'last_name', 'email', 'phone_number',
            'profile_photo', 'gender', 'dob', 'address', 'city', 'state', 'country', 'pincode',
            'bio', 'qualification', 'linkedin_link', 'facebook_link', 'twitter_link', 'is_active',
            'course', 'batch', 'admission_date', 
            'payment_amount', 'payment_date'
        ]

class StudentCreationForm(DateValidationMixin, forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'custom-input', 'style': 'padding-right: 35px;'}), required=True, label="Password")
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'custom-input', 'style': 'padding-right: 35px;'}), required=True, label="Confirm Password")

    class Meta:
        model = CustomUser
        fields = [
            'first_name', 'last_name', 'email', 'phone_number',
            'profile_photo', 'gender', 'dob', 'address', 'city', 'state', 'country', 'pincode',
            'is_active', 'course', 'batch', 'admission_date', 'enrollment_status', 
            'payment_amount', 'payment_date', 'payment_status', 
            'guardian_name', 'guardian_phone',
            'linkedin_link', 'facebook_link', 'twitter_link'
        ]

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Password and Confirm Password do not match.")
        
        return cleaned_data

class StudentChangeForm(DateValidationMixin, forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = [
            'first_name', 'last_name', 'email', 'phone_number',
            'profile_photo', 'gender', 'dob', 'address', 'city', 'state', 'country', 'pincode',
            'is_active', 'course', 'batch', 'admission_date', 'enrollment_status', 
            'payment_amount', 'payment_date', 'payment_status', 
            'guardian_name', 'guardian_phone',
            'linkedin_link', 'facebook_link', 'twitter_link'
        ]

class UserCreationForm(DateValidationMixin, forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'custom-input', 'placeholder': 'Enter password'}), required=True)
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'custom-input', 'placeholder': 'Confirm password'}), required=True)

    class Meta:
        model = CustomUser
        fields = '__all__'
        exclude = ['username', 'is_superuser', 'is_staff', 'is_active', 'date_joined', 'last_login', 'groups', 'user_permissions', 'initial_password', 'student_code']
        widgets = {
            'role': forms.Select(attrs={'class': 'custom-input'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match.")
        return cleaned_data

class UserChangeForm(DateValidationMixin, forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = '__all__'
        exclude = ['username', 'is_superuser', 'is_staff', 'is_active', 'date_joined', 'last_login', 'groups', 'user_permissions', 'initial_password', 'student_code', 'password']
        widgets = {
            'role': forms.Select(attrs={'class': 'custom-input'}),
        }
