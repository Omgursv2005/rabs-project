from django.contrib.auth.models import User
from django.db import models

ACTION_CHOICES = [
    ('booking_created', 'Booking Created'),
    ('booking_updated', 'Booking Updated'),
    ('booking_status_changed', 'Booking Status Changed'),
    ('resource_updated', 'Resource Updated'),
]


class ActivityLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.action} - {self.created_at:%Y-%m-%d %H:%M}"
