from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Task

User = get_user_model()


def make_user(email, username, password='Qwerty12345!'):
    return User.objects.create_user(email=email, username=username, password=password)


class TaskDataTestCase(TestCase):
    """Общая фабрика: два пользователя с их задачами."""

    @classmethod
    def setUpTestData(cls):
        cls.owner = make_user('owner@example.com', 'owner')
        cls.stranger = make_user('stranger@example.com', 'stranger')
        cls.task = Task.objects.create(
            owner=cls.owner,
            title='Задача владельца',
            description='Сделать домашнюю работу',
            priority=Task.Priority.HIGH,
        )


class AuthRequiredTests(TaskDataTestCase):
    """Необходимость авторизации для страниц с данными пользователя."""

    def test_anonymous_redirects_to_login(self):
        urls = [
            reverse('task-list'),
            reverse('task-new'),
            reverse('task-edit', args=[self.task.id]),
            reverse('task-delete', args=[self.task.id]),
            reverse('task-toggle', args=[self.task.id]),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.url.startswith('/users/login/'))

    def test_logged_in_user_gets_list(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse('task-list'))
        self.assertEqual(response.status_code, 200)


class TaskListFilteringTests(TaskDataTestCase):
    """В списке видны только задачи текущего владельца."""

    def test_list_shows_only_own_tasks(self):
        Task.objects.create(owner=self.stranger, title='Чужая задача')

        self.client.force_login(self.owner)
        response = self.client.get(reverse('task-list'))

        self.assertContains(response, 'Задача владельца')
        self.assertNotContains(response, 'Чужая задача')
        self.assertEqual(list(response.context['tasks']), [self.task])


class TaskCreateTests(TaskDataTestCase):
    """Создание задачи автоматически назначает владельца."""

    def test_owner_assigned_automatically(self):
        self.client.force_login(self.stranger)
        data = {
            'title': 'Новая задача',
            'description': 'Описание новой задачи',
            'due_date': '2026-09-01T18:00',
            'priority': Task.Priority.NORMAL,
            'completed': 'on',
        }
        response = self.client.post(reverse('task-new'), data)

        self.assertRedirects(response, reverse('task-list'))
        task = Task.objects.get(title='Новая задача')
        self.assertEqual(task.owner, self.stranger)
        self.assertNotEqual(task.owner, self.owner)
        self.assertTrue(task.completed)
        self.assertEqual(task.priority, Task.Priority.NORMAL)
        default_task = Task.objects.create(owner=self.owner, title='Без приоритета')
        self.assertEqual(default_task.priority, Task.Priority.NORMAL)

    def test_invalid_due_date_shows_form_error_not_500(self):
        self.client.force_login(self.owner)
        response = self.client.post(reverse('task-new'), {'title': 'Плохая дата', 'due_date': 'не дата'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Срок выполнения')
        form = response.context['form']
        self.assertTrue(form.errors)


class TaskEditTests(TaskDataTestCase):
    """Редактирование доступно только владельцу."""

    def test_stranger_cannot_edit_foreign_task(self):
        self.client.force_login(self.stranger)
        response = self.client.post(
            reverse('task-edit', args=[self.task.id]),
            {'title': 'Взломано', 'priority': Task.Priority.LOW},
        )
        self.assertEqual(response.status_code, 404)
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, 'Задача владельца')

    def test_owner_can_edit_task(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse('task-edit', args=[self.task.id]),
            {'title': 'Новое название', 'description': '', 'priority': Task.Priority.LOW},
        )
        self.assertRedirects(response, reverse('task-list'))
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, 'Новое название')
        self.assertEqual(self.task.priority, Task.Priority.LOW)


class TaskDeleteTests(TaskDataTestCase):
    """Удаление доступно только владельцу и только методом POST."""

    def test_stranger_cannot_delete_foreign_task(self):
        self.client.force_login(self.stranger)
        response = self.client.post(reverse('task-delete', args=[self.task.id]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Task.objects.filter(id=self.task.id).exists())

    def test_delete_requires_post(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse('task-delete', args=[self.task.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Подтверждение')
        self.assertTrue(Task.objects.filter(id=self.task.id).exists())

        response = self.client.post(reverse('task-delete', args=[self.task.id]))
        self.assertRedirects(response, reverse('task-list'))
        self.assertFalse(Task.objects.filter(id=self.task.id).exists())


class TaskToggleTests(TaskDataTestCase):
    """Переключение состояния выполняется POST-запросом владельца."""

    def test_toggle_completes_and_returns_task(self):
        self.client.force_login(self.owner)

        response = self.client.post(reverse('task-toggle', args=[self.task.id]))
        self.assertRedirects(response, reverse('task-list'))
        self.task.refresh_from_db()
        self.assertTrue(self.task.completed)

        response = self.client.post(reverse('task-toggle', args=[self.task.id]))
        self.task.refresh_from_db()
        self.assertFalse(self.task.completed)

    def test_toggle_get_not_allowed(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse('task-toggle', args=[self.task.id]))
        self.assertEqual(response.status_code, 405)
        self.task.refresh_from_db()
        self.assertFalse(self.task.completed)


class NotFoundTests(TaskDataTestCase):
    """Несуществующий ID возвращает 404, а не 500."""

    def test_missing_id_returns_404(self):
        self.client.force_login(self.owner)
        urls = [
            reverse('task-edit', args=[9999]),
            reverse('task-delete', args=[9999]),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 404)

    def test_missing_id_post_returns_404(self):
        self.client.force_login(self.owner)
        response = self.client.post(reverse('task-delete', args=[9999]))
        self.assertEqual(response.status_code, 404)
        response = self.client.post(reverse('task-toggle', args=[9999]))
        self.assertEqual(response.status_code, 404)
