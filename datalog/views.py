from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from .models import DataLog
from .forms import DataLogForm


def log_list(request):

    search = request.GET.get('search', '')
    status = request.GET.get('status', '')

    logs = DataLog.objects.all().order_by('-created_at')

    if search:
        logs = logs.filter(
            Q(title__icontains=search) |
            Q(employee__first_name__icontains=search) |
            Q(employee__last_name__icontains=search)
        )

    if status:
        logs = logs.filter(status=status)

    total_logs = DataLog.objects.count()
    pending_logs = DataLog.objects.filter(status='Pending').count()
    completed_logs = DataLog.objects.filter(status='Completed').count()

    context = {
        'logs': logs,
        'search': search,
        'status': status,
        'total_logs': total_logs,
        'pending_logs': pending_logs,
        'completed_logs': completed_logs,
    }

    return render(request, 'datalog/log_list.html', context)


def add_log(request):

    if request.method == "POST":

        form = DataLogForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('log_list')

    else:
        form = DataLogForm()

    return render(request, 'datalog/add_log.html', {'form': form})


def edit_log(request, id):

    log = get_object_or_404(DataLog, id=id)

    if request.method == "POST":

        form = DataLogForm(request.POST, instance=log)

        if form.is_valid():
            form.save()
            return redirect('log_list')

    else:
        form = DataLogForm(instance=log)

    return render(request, 'datalog/edit_log.html', {'form': form})


def delete_log(request, id):

    log = get_object_or_404(DataLog, id=id)

    if request.method == "POST":
        log.delete()
        return redirect('log_list')

    return render(request, 'datalog/delete_log.html', {'log': log})