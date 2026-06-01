from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Account created.')
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile(request):
    from projects.models import Task, Project
    from django.db.models import Q
    user = request.user
    context = {
        'total_tasks': Task.objects.filter(assignee=user).count(),
        'done_tasks': Task.objects.filter(assignee=user, status='done').count(),
        'projects': Project.objects.filter(Q(owner=user) | Q(members=user)).distinct().count(),
    }
    return render(request, 'accounts/profile.html', context)
