from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import TaskForm
from .models import Task


def home(request):
    if request.user.is_authenticated:
        return redirect('tasks')
    return render(request, 'home.html')


def signup(request):
    form = UserCreationForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('tasks')
    return render(request, 'auth.html', {'form': form, 'heading': 'Registro'})


def signin(request):
    form = AuthenticationForm(request, data=request.POST
                              if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect('tasks')
    return render(request, 'auth.html', {'form': form, 'heading': 'Iniciar sesión'})


@login_required
@require_POST
def signout(request):
    logout(request)
    return redirect('home')


@login_required
def tasks(request):
    rows = Task.objects.filter(user=request.user,
                              datecompleted__isnull=True).order_by('-created')
    return render(request, 'tasks.html', {'tasks': rows, 'heading': 'Pendientes'})


@login_required
def completed(request):
    rows = Task.objects.filter(user=request.user,
                              datecompleted__isnull=False).order_by('-datecompleted')
    return render(request, 'tasks.html', {'tasks': rows, 'heading': 'Completadas'})


@login_required
def create_task(request):
    form = TaskForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        task = form.save(commit=False)
        task.user = request.user
        task.save()
        return redirect('tasks')
    return render(request, 'task_form.html', {'form': form, 'heading': 'Crear tarea'})


@login_required
def task_detail(request, task_id):
    task = get_object_or_404(Task, pk=task_id, user=request.user)
    form = TaskForm(request.POST if request.method == 'POST' else None,
                    instance=task)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('tasks' if task.datecompleted is None else 'completed')
    return render(request, 'task_form.html',
                  {'form': form, 'task': task, 'heading': 'Editar tarea'})


@login_required
@require_POST
def complete_task(request, task_id):
    task = get_object_or_404(Task, pk=task_id, user=request.user)
    if task.datecompleted is None:
        task.datecompleted = timezone.now()
        task.save(update_fields=['datecompleted'])
    return redirect('completed')


@login_required
@require_POST
def delete_task(request, task_id):
    task = get_object_or_404(Task, pk=task_id, user=request.user)
    task.delete()
    return redirect('tasks')
