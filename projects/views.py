from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Q, Count
from datetime import date, timedelta
from .models import Project, Task, Comment, Tag
from .forms import ProjectForm, TaskForm, CommentForm


@login_required
def dashboard(request):
    user = request.user
    my_projects = Project.objects.filter(
        Q(owner=user) | Q(members=user)
    ).distinct().order_by('-updated_at')

    stats = {
        'total_projects': my_projects.count(),
        'active_projects': my_projects.filter(status='active').count(),
        'my_tasks': Task.objects.filter(assignee=user).exclude(status='done').count(),
        'overdue_tasks': sum(1 for t in Task.objects.filter(assignee=user).exclude(status='done') if t.is_overdue),
    }

    recent_projects = my_projects[:6]
    my_tasks = Task.objects.filter(assignee=user).exclude(status='done').order_by('due_date')[:10]

    # Chart data: tasks by status
    task_status_data = {
        'todo': Task.objects.filter(project__in=my_projects, status='todo').count(),
        'in_progress': Task.objects.filter(project__in=my_projects, status='in_progress').count(),
        'review': Task.objects.filter(project__in=my_projects, status='review').count(),
        'done': Task.objects.filter(project__in=my_projects, status='done').count(),
    }

    return render(request, 'dashboard.html', {
        'stats': stats,
        'recent_projects': recent_projects,
        'my_tasks': my_tasks,
        'task_status_data': task_status_data,
        'today': date.today(),
    })


@login_required
def project_list(request):
    user = request.user
    qs = Project.objects.filter(
        Q(owner=user) | Q(members=user)
    ).distinct()

    status_filter = request.GET.get('status', '')
    priority_filter = request.GET.get('priority', '')
    search = request.GET.get('q', '')

    if status_filter:
        qs = qs.filter(status=status_filter)
    if priority_filter:
        qs = qs.filter(priority=priority_filter)
    if search:
        qs = qs.filter(Q(name__icontains=search) | Q(description__icontains=search))

    qs = qs.order_by('-updated_at')
    return render(request, 'projects/list.html', {
        'projects': qs,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
        'search': search,
    })


@login_required
def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST, user=request.user)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            form.save_m2m()
            messages.success(request, f'Project "{project.name}" created successfully!')
            return redirect('project_detail', pk=project.pk)
    else:
        form = ProjectForm(user=request.user)
    return render(request, 'projects/form.html', {'form': form, 'title': 'New Project'})


@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    user = request.user
    if project.owner != user and user not in project.members.all():
        messages.error(request, "You don't have access to this project.")
        return redirect('project_list')

    tasks_by_status = {
        'todo': project.tasks.filter(status='todo').order_by('priority'),
        'in_progress': project.tasks.filter(status='in_progress').order_by('priority'),
        'review': project.tasks.filter(status='review').order_by('priority'),
        'done': project.tasks.filter(status='done').order_by('-updated_at'),
    }
    status_columns = [
        ('todo', 'To Do', 'bg-gray-200 text-gray-700 dark:bg-gray-600 dark:text-gray-200'),
        ('in_progress', 'In Progress', 'bg-blue-200 text-blue-800 dark:bg-blue-800 dark:text-blue-100'),
        ('review', 'In Review', 'bg-yellow-200 text-yellow-800 dark:bg-yellow-700 dark:text-yellow-100'),
        ('done', 'Done', 'bg-green-200 text-green-800 dark:bg-green-800 dark:text-green-100'),
    ]
    return render(request, 'projects/detail.html', {
        'project': project,
        'tasks_by_status': tasks_by_status,
        'status_columns': status_columns,
        'today': date.today(),
    })


@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Project updated successfully!')
            return redirect('project_detail', pk=project.pk)
    else:
        form = ProjectForm(instance=project, user=request.user)
    return render(request, 'projects/form.html', {'form': form, 'title': 'Edit Project', 'project': project})


@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    if request.method == 'POST':
        name = project.name
        project.delete()
        messages.success(request, f'Project "{name}" deleted.')
        return redirect('project_list')
    return render(request, 'projects/confirm_delete.html', {'object': project, 'type': 'project'})


@login_required
def task_create(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)
    if request.method == 'POST':
        form = TaskForm(request.POST, project=project)
        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            task.save()
            messages.success(request, f'Task "{task.title}" created!')
            return redirect('project_detail', pk=project.pk)
    else:
        form = TaskForm(project=project)
    return render(request, 'tasks/form.html', {'form': form, 'project': project, 'title': 'New Task'})


@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk)
    comment_form = CommentForm()
    if request.method == 'POST':
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.task = task
            comment.author = request.user
            comment.save()
            messages.success(request, 'Comment added.')
            return redirect('task_detail', pk=pk)
    return render(request, 'tasks/detail.html', {
        'task': task,
        'comment_form': comment_form,
        'today': date.today(),
    })


@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task, project=task.project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated!')
            return redirect('task_detail', pk=pk)
    else:
        form = TaskForm(instance=task, project=task.project)
    return render(request, 'tasks/form.html', {'form': form, 'project': task.project, 'title': 'Edit Task', 'task': task})


@login_required
def task_update_status(request, pk):
    task = get_object_or_404(Task, pk=pk)
    new_status = request.POST.get('status')
    valid = [s[0] for s in Task.STATUS_CHOICES]
    if new_status in valid:
        task.status = new_status
        task.save()
    next_url = request.POST.get('next', '')
    if next_url:
        return redirect(next_url)
    return redirect('project_detail', pk=task.project.pk)


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    project = task.project
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Task deleted.')
        return redirect('project_detail', pk=project.pk)
    return render(request, 'projects/confirm_delete.html', {'object': task, 'type': 'task', 'project': project})


@login_required
def my_tasks(request):
    tasks = Task.objects.filter(assignee=request.user).order_by('status', 'due_date')
    status_filter = request.GET.get('status', '')
    if status_filter:
        tasks = tasks.filter(status=status_filter)
    return render(request, 'tasks/my_tasks.html', {
        'tasks': tasks,
        'status_filter': status_filter,
        'today': date.today(),
        'task_statuses': Task.STATUS_CHOICES,
    })
