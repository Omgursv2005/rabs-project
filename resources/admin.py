from django.contrib import admin
from .models import Resource

@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'capacity', 'is_available', 'created_at')
    list_filter = ('category', 'is_available')
    search_fields = ('name', 'category')
