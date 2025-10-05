from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import get_user_model
from .models import CustomerProfile, SupplierProfile

User = get_user_model()

# --------------------
# CUSTOMER REGISTRATION
# --------------------
class CustomerRegistrationForm(UserCreationForm):
    phone = forms.CharField(max_length=15, required=False)
    street_address = forms.CharField(max_length=255, required=False)
    city = forms.CharField(max_length=100, required=False)
    province = forms.CharField(max_length=100, required=False)
    zip_code = forms.CharField(max_length=20, required=False)

    class Meta:
        model = User
        fields = ("username", "email", "phone", "street_address", "city", "province", "zip_code", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'customer'
        user.is_active = False  # ✅ Require email verification
        if commit:
            user.save()
            CustomerProfile.objects.update_or_create(
                user=user,
                defaults={
                    'phone': self.cleaned_data.get('phone', ''),
                    'street_address': self.cleaned_data.get('street_address', ''),
                    'city': self.cleaned_data.get('city', ''),
                    'province': self.cleaned_data.get('province', ''),
                    'zip_code': self.cleaned_data.get('zip_code', ''),
                }
            )
        return user


# --------------------
# SUPPLIER REGISTRATION
# --------------------
class SupplierRegistrationForm(UserCreationForm):
    phone = forms.CharField(max_length=15, required=True)
    street_address = forms.CharField(max_length=255, required=True)
    city = forms.CharField(max_length=100, required=True)
    province = forms.CharField(max_length=100, required=True)
    zip_code = forms.CharField(max_length=20, required=True)
    company_name = forms.CharField(max_length=100, required=True)
    business_registration = forms.CharField(max_length=50, required=False)

    class Meta:
        model = User
        fields = ("username", "email", "phone", "street_address", "city", "province", "zip_code", "company_name", "business_registration", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'supplier'
        user.is_approved = False
        user.is_active = False  # ✅ Require email verification
        if commit:
            user.save()
            SupplierProfile.objects.update_or_create(
                user=user,
                defaults={
                    'phone': self.cleaned_data.get('phone', ''),
                    'address': ', '.join([
                        self.cleaned_data.get('street_address', ''),
                        self.cleaned_data.get('city', ''),
                        self.cleaned_data.get('province', ''),
                        self.cleaned_data.get('zip_code', '')
                    ]),
                    'company_name': self.cleaned_data.get('company_name', ''),
                    'business_registration': self.cleaned_data.get('business_registration', ''),
                }
            )
        return user


# --------------------
# ADMIN/STAFF CREATION
# --------------------
class AdminUserCreationForm(UserCreationForm):
    role = forms.ChoiceField(
        choices=[
            ('admin', 'Admin'),
            ('manager', 'Manager'),
            ('staff', 'Staff'),
            ('delivery', 'Delivery Confirmation'),
            ('customer', 'Customer'),
            ('supplier', 'Supplier'),
        ]
    )

    class Meta:
        model = User
        fields = ("username", "email", "role", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = self.cleaned_data.get('role')
        user.is_active = True  # ✅ Assume internal creation skips email verification
        if commit:
            user.save()
        return user

# --------------------
# LOGIN FORM (supports custom template fields if needed)
# --------------------
class CustomAuthenticationForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Username or Email'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))
