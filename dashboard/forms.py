from django import forms
from django.contrib.auth.models import User
from designs.models import Design, Category, SubCategory, Tag, Review
from checkout.models import Order, Coupon, Payment
from blog.models import Blog, BlogCategory, Comment
from custom_orders.models import CustomOrder
from core.models import Contact, Newsletter, PremiumPlan, UserMembership
from accounts.models import Profile, Notification
from .models import (
    SiteSetting, NavigationLink, HomepageSection, FooterLink,
    Testimonial, FAQ, SystemLog, AdminNotification, Backup,
    MediaFolder, MediaFile, Permission, Role, UserRole
)


class DesignForm(forms.ModelForm):
    class Meta:
        model = Design
        fields = '__all__'
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5, 'class': 'rich-editor'}),
            'short_description': forms.Textarea(attrs={'rows': 3}),
            'features': forms.Textarea(attrs={'rows': 3, 'class': 'json-input'}),
            'whats_included': forms.Textarea(attrs={'rows': 3, 'class': 'json-input'}),
            'system_requirements': forms.Textarea(attrs={'rows': 3}),
            'installation_guide': forms.Textarea(attrs={'rows': 5, 'class': 'rich-editor'}),
            'change_logs': forms.Textarea(attrs={'rows': 4}),
            'version_history': forms.Textarea(attrs={'rows': 4}),
            'release_date': forms.DateInput(attrs={'type': 'date'}),
        }


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = '__all__'
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class SubCategoryForm(forms.ModelForm):
    class Meta:
        model = SubCategory
        fields = '__all__'
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class TagForm(forms.ModelForm):
    class Meta:
        model = Tag
        fields = '__all__'


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = '__all__'
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3}),
            'admin_reply': forms.Textarea(attrs={'rows': 3}),
        }


class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'is_active', 'is_staff', 'is_superuser']


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['avatar', 'bio', 'website', 'twitter', 'dribbble', 'is_premium', 'premium_expiry']


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['status', 'notes', 'payment_method', 'billing_name', 'billing_email']


class CouponForm(forms.ModelForm):
    class Meta:
        model = Coupon
        fields = '__all__'
        widgets = {
            'valid_from': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'valid_to': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }


class BlogForm(forms.ModelForm):
    class Meta:
        model = Blog
        fields = '__all__'
        widgets = {
            'content': forms.Textarea(attrs={'rows': 15, 'class': 'rich-editor'}),
            'excerpt': forms.Textarea(attrs={'rows': 3}),
        }


class BlogCategoryForm(forms.ModelForm):
    class Meta:
        model = BlogCategory
        fields = '__all__'


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = '__all__'
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3}),
        }


class CustomOrderForm(forms.ModelForm):
    class Meta:
        model = CustomOrder
        fields = '__all__'
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'admin_notes': forms.Textarea(attrs={'rows': 3}),
            'response': forms.Textarea(attrs={'rows': 3}),
            'deadline': forms.DateInput(attrs={'type': 'date'}),
        }


class SiteSettingForm(forms.ModelForm):
    class Meta:
        model = SiteSetting
        fields = '__all__'


class NavigationLinkForm(forms.ModelForm):
    class Meta:
        model = NavigationLink
        fields = '__all__'


class HomepageSectionForm(forms.ModelForm):
    class Meta:
        model = HomepageSection
        fields = '__all__'
        widgets = {
            'content': forms.Textarea(attrs={'rows': 5, 'class': 'json-input'}),
        }


class FooterLinkForm(forms.ModelForm):
    class Meta:
        model = FooterLink
        fields = '__all__'


class TestimonialForm(forms.ModelForm):
    class Meta:
        model = Testimonial
        fields = '__all__'
        widgets = {
            'content': forms.Textarea(attrs={'rows': 4}),
        }


class FAQForm(forms.ModelForm):
    class Meta:
        model = FAQ
        fields = '__all__'
        widgets = {
            'answer': forms.Textarea(attrs={'rows': 4}),
        }


class AdminNotificationForm(forms.ModelForm):
    class Meta:
        model = AdminNotification
        fields = '__all__'
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4}),
        }


class BackupForm(forms.ModelForm):
    class Meta:
        model = Backup
        fields = '__all__'


class MediaFolderForm(forms.ModelForm):
    class Meta:
        model = MediaFolder
        fields = '__all__'


class PermissionForm(forms.ModelForm):
    class Meta:
        model = Permission
        fields = '__all__'


class RoleForm(forms.ModelForm):
    class Meta:
        model = Role
        fields = '__all__'


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = '__all__'


class PremiumPlanForm(forms.ModelForm):
    class Meta:
        model = PremiumPlan
        fields = '__all__'
        widgets = {
            'features': forms.Textarea(attrs={'rows': 5, 'class': 'json-input'}),
        }


class NewsletterForm(forms.ModelForm):
    class Meta:
        model = Newsletter
        fields = '__all__'
