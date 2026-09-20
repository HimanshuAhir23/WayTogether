from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from organizations.models import Organization, OrganizationDomain

User = get_user_model()


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={'class': 'stitch-input', 'placeholder': 'First Name'}))
    last_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={'class': 'stitch-input', 'placeholder': 'Last Name'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'stitch-input', 'placeholder': 'Organization Email (e.g. user@medicaps.ac.in)'}))
    phone_number = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={'class': 'stitch-input', 'placeholder': 'Phone Number'}))
    organization = forms.ModelChoiceField(
        queryset=Organization.objects.filter(is_active=True),
        required=True,
        widget=forms.Select(attrs={'class': 'stitch-select'}),
        help_text="Select your participating organization",
    )

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "phone_number", "organization"]
        widgets = {
            'username': forms.TextInput(attrs={'class': 'stitch-input', 'placeholder': 'Username'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get("email", "").lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        org = cleaned_data.get("organization")

        if email and org:
            domain = email.split("@")[-1] if "@" in email else ""
            valid_domains = OrganizationDomain.objects.filter(organization=org).values_list("domain", flat=True)
            if valid_domains and domain not in valid_domains:
                raise forms.ValidationError(
                    f"Email domain '@{domain}' does not match allowed domains for {org.name} ({', '.join(valid_domains)})."
                )
        return cleaned_data


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone_number", "bio", "avatar_url", "emergency_contact_name", "emergency_contact_phone"]
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'stitch-input'}),
            'last_name': forms.TextInput(attrs={'class': 'stitch-input'}),
            'phone_number': forms.TextInput(attrs={'class': 'stitch-input'}),
            'bio': forms.Textarea(attrs={'class': 'stitch-input', 'rows': 3}),
            'avatar_url': forms.URLInput(attrs={'class': 'stitch-input', 'placeholder': 'https://...'}),
            'emergency_contact_name': forms.TextInput(attrs={'class': 'stitch-input'}),
            'emergency_contact_phone': forms.TextInput(attrs={'class': 'stitch-input'}),
        }
