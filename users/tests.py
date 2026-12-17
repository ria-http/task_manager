from django.test import TestCase
from django.urls import reverse

from .models import User


class LogoutTests(TestCase):
    """Выход выполняется только POST-запросом (сценарий приёмки №12)."""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email='user@example.com', username='user', password='Qwerty12345!'
        )

    def test_logout_with_post_ends_session(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('login'))
        response = self.client.get(reverse('task-list'))
        self.assertEqual(response.status_code, 302)

    def test_logout_with_get_not_allowed(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('logout'))
        self.assertEqual(response.status_code, 405)


class RegistrationTests(TestCase):
    """Сценарий приёмки №2: регистрация создаёт пользователя и выполняет вход."""

    def test_register_creates_user_and_logs_in(self):
        data = {
            'email': 'new@example.com',
            'username': 'new_user',
            'password1': 'Qwerty12345!',
            'password2': 'Qwerty12345!',
        }
        response = self.client.post(reverse('register'), data)
        self.assertRedirects(response, reverse('task-list'))
        self.assertTrue(User.objects.filter(email='new@example.com').exists())
        response = self.client.get(reverse('task-list'))
        self.assertEqual(response.status_code, 200)


class LoginTests(TestCase):
    """Вход по email и паролю; аноним перенаправляется на страницу входа."""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email='user@example.com', username='user', password='Qwerty12345!'
        )

    def test_anonymous_redirects_to_login_page(self):
        response = self.client.get(reverse('task-list'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('task-list')}")

    def test_login_with_valid_credentials(self):
        data = {'email': 'user@example.com', 'password': 'Qwerty12345!'}
        response = self.client.post(reverse('login'), data)
        self.assertRedirects(response, reverse('task-list'))
        response = self.client.get(reverse('task-list'))
        self.assertEqual(response.status_code, 200)

    def test_login_with_invalid_credentials_shows_error(self):
        data = {'email': 'user@example.com', 'password': 'wrong-password'}
        response = self.client.post(reverse('login'), data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Неверный email или пароль')
