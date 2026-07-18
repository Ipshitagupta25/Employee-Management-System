from django.contrib import admin
from .models import DataLog

@admin.register(DataLog)
class DataLogAdmin(admin.ModelAdmin):

    list_display = (
        'employee',
        'title',
        'log_type',
        'status',
        'created_at'
    )

    search_fields = (
        'title',
        'employee__first_name',
        'employee__last_name'
    )

    list_filter = (
        'log_type',
        'status'
    )