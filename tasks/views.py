from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Case, When, Value, IntegerField, F
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from .forms import TaskForm
from .models import Task


class HomeView(View):
    """Главная страница, доступна всем."""

    def get(self, request):
        return render(request, 'home.html')


class TaskListView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request):
        priority_order = Case(
            When(priority=Task.Priority.HIGH, then=Value(0)),
            When(priority=Task.Priority.NORMAL, then=Value(1)),
            When(priority=Task.Priority.LOW, then=Value(2)),
            output_field=IntegerField(),
        )
        tasks = (
            Task.objects.filter(owner=request.user)
            .annotate(priority_order=priority_order)
            .order_by(
                'completed',
                'priority_order',
                F('due_date').asc(nulls_last=True),
                'date_added',
            )
        )
        return render(request, 'tasks/task_list.html', {'tasks': tasks})


class TaskCreateView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request):
        form = TaskForm()
        return render(request, 'tasks/task_form.html', {'form': form, 'page_title': 'Новая задача'})

    def post(self, request):
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.owner = request.user
            task.save()
            return redirect('task-list')

        return render(request, 'tasks/task_form.html', {'form': form, 'page_title': 'Новая задача'})


class TaskEditView(LoginRequiredMixin, View):
    """Редактирование задачи. Доступно только владельцу."""

    login_url = 'login'

    def get(self, request, task_id):
        task = get_object_or_404(Task, id=task_id, owner=request.user)
        form = TaskForm(instance=task)
        return render(request, 'tasks/task_edit.html', {'task': task, 'form': form})

    def post(self, request, task_id):
        task = get_object_or_404(Task, id=task_id, owner=request.user)
        form = TaskForm(request.POST, instance=task)

        if form.is_valid():
            form.save()
            return redirect('task-list')

        return render(request, 'tasks/task_edit.html', {'task': task, 'form': form})


class TaskDeleteView(LoginRequiredMixin, View):
    """Удаление задачи с подтверждением. Только владельцу, только POST."""

    login_url = 'login'

    def get(self, request, task_id):
        task = get_object_or_404(Task, id=task_id, owner=request.user)
        return render(request, 'tasks/task_confirm_delete.html', {'task': task})

    def post(self, request, task_id):
        task = get_object_or_404(Task, id=task_id, owner=request.user)
        task.delete()
        return redirect('task-list')


class TaskToggleView(LoginRequiredMixin, View):
    """Переключение состояния «выполнена / в работе». Только POST."""

    login_url = 'login'

    def post(self, request, task_id):
        task = get_object_or_404(Task, id=task_id, owner=request.user)

        task.completed = not task.completed
        task.save(update_fields=['completed'])

        return redirect('task-list')

    def get(self, request, task_id):
        return HttpResponseNotAllowed(['POST'])
