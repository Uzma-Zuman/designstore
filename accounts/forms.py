from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordChangeForm as DjangoPasswordChangeForm
from .models import Profile


# ================= LOGIN =================

class LoginForm(forms.Form):
    username = forms.CharField(max_length=150, widget=forms.TextInput(attrs={
        'class': 'input', 'placeholder': 'Username or Email', 'autocomplete': 'username'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'input', 'placeholder': 'Password', 'autocomplete': 'current-password'
    }))
    remember_me = forms.BooleanField(required=False, initial=True, widget=forms.CheckboxInput(attrs={
        'class': 'remember-checkbox'
    }))


# ================= REGISTER =================

class RegisterForm(forms.ModelForm):
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'input', 'placeholder': 'Email address', 'autocomplete': 'email'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'input', 'placeholder': 'Create password', 'autocomplete': 'new-password'
    }))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'input', 'placeholder': 'Confirm password', 'autocomplete': 'new-password'
    }))

    class Meta:
        model = User
        fields = ['username', 'email']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'input', 'placeholder': 'Username', 'autocomplete': 'username'
            }),
        }

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('This username is already taken.')
        return username

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm = cleaned_data.get('confirm_password')
        if password and confirm and password != confirm:
            raise forms.ValidationError('Passwords do not match.')
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


# ================= PROFILE UPDATE =================

class ProfileUpdateForm(forms.ModelForm):
    first_name = forms.CharField(max_length=30, required=False, widget=forms.TextInput(attrs={
        'class': 'input', 'placeholder': 'First name'
    }))
    last_name = forms.CharField(max_length=30, required=False, widget=forms.TextInput(attrs={
        'class': 'input', 'placeholder': 'Last name'
    }))
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'input', 'placeholder': 'Email address'
    }))

    class Meta:
        model = Profile
        fields = ['bio', 'website', 'twitter', 'dribbble', 'avatar']
        widgets = {
            'bio': forms.Textarea(attrs={
                'class': 'input contact-textarea', 'placeholder': 'Tell us about yourself...', 'rows': 4
            }),
            'website': forms.URLInput(attrs={'class': 'input', 'placeholder': 'https://yoursite.com'}),
            'twitter': forms.TextInput(attrs={'class': 'input', 'placeholder': '@username'}),
            'dribbble': forms.TextInput(attrs={'class': 'input', 'placeholder': 'username'}),
            'avatar': forms.FileInput(attrs={'class': 'input-file'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email

    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        email = self.cleaned_data['email']
        if email != user.email:
            user.email = email
        if commit:
            user.save()
            profile.save()
        return profile


# ================= PASSWORD CHANGE =================

class CustomPasswordChangeForm(DjangoPasswordChangeForm):
    old_password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'input', 'placeholder': 'Current password', 'autocomplete': 'current-password'
    }))
    new_password1 = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'input', 'placeholder': 'New password', 'autocomplete': 'new-password'
    }))
    new_password2 = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'input', 'placeholder': 'Confirm new password', 'autocomplete': 'new-password'
    }))
