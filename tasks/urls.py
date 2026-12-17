from django.urls import path

from .views import (
    TaskCreateView,
    TaskDeleteView,
    TaskEditView,
    TaskListView,
    TaskToggleView,
)

urlpatterns = [
    path('', TaskListView.as_view(), name='task-list'),
    path('new/', TaskCreateView.as_view(), name='task-new'),
    path('<int:task_id>/edit/', TaskEditView.as_view(), name='task-edit'),
    path('<int:task_id>/delete/', TaskDeleteView.as_view(), name='task-delete'),
    path('<int:task_id>/toggle/', TaskToggleView.as_view(), name='task-toggle'),
]
