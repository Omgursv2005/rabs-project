from django.db import models

CATEGORY_CHOICES = [
    ('Room', 'Room'),
    ('Lab', 'Lab'),
    ('Equipment', 'Equipment'),
    ('Projector', 'Projector'),
    ('Other', 'Other'),
]


class Resource(models.Model):
    name = models.CharField(max_length=120)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='Room')
    description = models.TextField(blank=True)
    capacity = models.PositiveIntegerField(default=1)
    is_available = models.BooleanField(default=True)
    image = models.ImageField(upload_to='resources/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
