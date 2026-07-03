from django.db import models
from django.contrib.auth.models import User


# ================= CUSTOM DESIGN REQUEST =================

class CustomOrder(models.Model):
    PROJECT_TYPES = (
        ('web', 'Website'),
        ('mobile', 'Mobile App'),
        ('dashboard', 'Dashboard'),
        ('saas', 'SaaS Application'),
        ('landing', 'Landing Page'),
        ('other', 'Other'),
    )

    STATUS = (
        ('pending', 'Pending'),
        ('review', 'Under Review'),
        ('progress', 'In Progress'),
        ('revision', 'Revisions'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='custom_orders')
    project_type = models.CharField(max_length=20, choices=PROJECT_TYPES)
    budget = models.CharField(max_length=100)
    deadline = models.DateField()
    description = models.TextField()
    reference_file = models.FileField(upload_to='references/', blank=True, null=True)
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    admin_notes = models.TextField(blank=True)
    response = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.get_project_type_display()}'
