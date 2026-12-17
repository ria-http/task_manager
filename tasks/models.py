from django.conf import settings
from django.db import models
from django.utils import timezone


class Task(models.Model):
    """Задача, принадлежащая вошедшему пользователю."""

    class Priority(models.TextChoices):
        LOW = 'low', 'Низкий'
        NORMAL = 'normal', 'Обычный'
        HIGH = 'high', 'Высокий'

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tasks',
        verbose_name='Владелец задачи',
    )
    title = models.CharField(max_length=200, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')
    date_added = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    due_date = models.DateTimeField(null=True, blank=True, verbose_name='Срок выполнения')
    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.NORMAL,
        verbose_name='Приоритет',
    )
    completed = models.BooleanField(default=False, verbose_name='Выполнена')

    class Meta:
        verbose_name = 'Задача'
        verbose_name_plural = 'Задачи'
        db_table = 'tasks'

    def __str__(self):
        return self.title

    @property
    def is_overdue(self):
        """Просроченная невыполненная задача (срок уже прошёл)."""
        return bool(self.due_date and not self.completed and self.due_date < timezone.now())
