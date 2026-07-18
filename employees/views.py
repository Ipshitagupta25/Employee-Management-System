from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from functools import wraps
from django.utils import timezone
from .models import Employee, Attendance, Leave, Department
from .forms import EmployeeForm, AttendanceForm, LeaveForm, AdminLeaveForm


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_superuser:
            return render(request, 'employees/not_authorized.html')
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
def home(request):
    context = {}
    if request.user.is_superuser:
        context['total_employees'] = Employee.objects.count()
        context['total_departments'] = Employee.objects.values('department').distinct().count()
        context['pending_leaves'] = Leave.objects.filter(status='pending').count()
        today = timezone.now().date()
        context['today_present'] = Attendance.objects.filter(date=today, status='present').count()

        activities = []
        recent_leaves = Leave.objects.all().order_by('-applied_on')[:3]
        for l in recent_leaves:
            activities.append(f"{l.employee} applied for leave ({l.get_status_display()})")
        recent_employees = Employee.objects.all().order_by('-id')[:2]
        for e in recent_employees:
            activities.append(f"New employee added: {e}")
        recent_attendance = Attendance.objects.all().order_by('-id')[:2]
        for a in recent_attendance:
            activities.append(f"Attendance marked for {a.employee} on {a.date}")
        context['activities'] = activities[:6]
    else:
        try:
            employee = Employee.objects.get(user=request.user)
            context['my_leaves_pending'] = Leave.objects.filter(employee=employee, status='pending').count()
            context['my_leaves_approved'] = Leave.objects.filter(employee=employee, status='approved').count()
        except Employee.DoesNotExist:
            pass
    return render(request, 'employees/home.html', context)


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            return render(request, 'employees/login.html', {'error': 'Invalid username or password'})

    return render(request, 'employees/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def employee_list(request):
    if request.user.is_superuser:
        employees = Employee.objects.all()
    else:
        employees = Employee.objects.filter(user=request.user)

    search_query = request.GET.get('search', '')
    department_filter = request.GET.get('department', '')

    if search_query:
        employees = employees.filter(first_name__icontains=search_query) | employees.filter(last_name__icontains=search_query) | employees.filter(email__icontains=search_query)

    if department_filter:
        employees = employees.filter(department__id=department_filter)

    departments = Department.objects.all()

    return render(request, 'employees/employee_list.html', {
        'employees': employees,
        'departments': departments,
        'search_query': search_query,
        'department_filter': department_filter,
    })


@login_required
def employee_detail(request, employee_id):
    employee = get_object_or_404(Employee, id=employee_id)
    if not request.user.is_superuser and employee.user != request.user:
        return render(request, 'employees/not_authorized.html')
    return render(request, 'employees/employee_detail.html', {'employee': employee})


@login_required
@admin_required
def add_employee(request):
    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('employee_list')
    else:
        form = EmployeeForm()
    return render(request, 'employees/add_employee.html', {'form': form})


@login_required
@admin_required
def edit_employee(request, employee_id):
    employee = get_object_or_404(Employee, id=employee_id)
    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            return redirect('employee_list')
    else:
        form = EmployeeForm(instance=employee)
    return render(request, 'employees/edit_employee.html', {'form': form, 'employee': employee})


@login_required
@admin_required
def delete_employee(request, employee_id):
    employee = get_object_or_404(Employee, id=employee_id)
    if request.method == 'POST':
        employee.delete()
        return redirect('employee_list')
    return render(request, 'employees/delete_employee.html', {'employee': employee})


@login_required
@admin_required
def mark_attendance(request):
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('attendance_list')
    else:
        form = AttendanceForm()
    return render(request, 'employees/mark_attendance.html', {'form': form})


@login_required
def attendance_list(request):
    if request.user.is_superuser:
        records = Attendance.objects.all().order_by('-date')
    else:
        records = Attendance.objects.filter(employee__user=request.user).order_by('-date')
    return render(request, 'employees/attendance_list.html', {'records': records})


@login_required
def apply_leave(request):
    if request.user.is_superuser:
        if request.method == 'POST':
            form = AdminLeaveForm(request.POST)
            if form.is_valid():
                form.save()
                return redirect('leave_list')
        else:
            form = AdminLeaveForm()
        return render(request, 'employees/apply_leave.html', {'form': form})

    try:
        employee = Employee.objects.get(user=request.user)
    except Employee.DoesNotExist:
        return render(request, 'employees/no_employee_linked.html')

    if request.method == 'POST':
        form = LeaveForm(request.POST)
        if form.is_valid():
            leave = form.save(commit=False)
            leave.employee = employee
            leave.save()
            return redirect('leave_list')
    else:
        form = LeaveForm()
    return render(request, 'employees/apply_leave.html', {'form': form})


@login_required
def leave_list(request):
    if request.user.is_superuser:
        leaves = Leave.objects.all().order_by('-applied_on')
    else:
        leaves = Leave.objects.filter(employee__user=request.user).order_by('-applied_on')
    return render(request, 'employees/leave_list.html', {'leaves': leaves})


@login_required
@admin_required
def update_leave_status(request, leave_id, new_status):
    leave = get_object_or_404(Leave, id=leave_id)
    leave.status = new_status
    leave.save()
    return redirect('leave_list')
