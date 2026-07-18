from django.db import models
from employees.models import Employee

class DataLog(models.Model):

    LOG_TYPES = [
        ('Attendance', 'Attendance'),
        ('Salary', 'Salary'),
        ('Leave', 'Leave'),
        ('Promotion', 'Promotion'),
        ('Transfer', 'Transfer'),
        ('Other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Completed', 'Completed'),
    ]

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE
    )

    title = models.CharField(max_length=100)

    log_type = models.CharField(
        max_length=30,
        choices=LOG_TYPES
    )

    description = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title