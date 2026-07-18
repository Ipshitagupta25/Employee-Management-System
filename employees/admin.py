from django.contrib import admin
from .models import Department, Employee, Attendance, Leave

admin.site.register(Department)
admin.site.register(Employee)
admin.site.register(Attendance)
admin.site.register(Leave)