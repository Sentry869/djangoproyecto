from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Task


class TaskSecurityTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.a = User.objects.create_user('a_test', password='A-test-only-123!')
        self.b = User.objects.create_user('b_test', password='B-test-only-123!')
        self.task = Task.objects.create(title='Privada', user=self.a)

    def test_anonymous_redirected(self):
        self.assertEqual(self.client.get(reverse('tasks')).status_code, 302)

    def test_owner_only(self):
        self.client.force_login(self.b)
        self.assertNotContains(self.client.get(reverse('tasks')), 'Privada')
        for name in ('task_detail', 'complete_task', 'delete_task'):
            url = reverse(name, args=[self.task.pk])
            self.assertEqual(self.client.post(url, {'title': 'intruso'}).status_code, 404)
        self.assertTrue(Task.objects.filter(pk=self.task.pk, title='Privada').exists())

    def test_crud(self):
        self.client.force_login(self.a)
        self.client.post(reverse('create_task'), {'title': 'Nueva'})
        task = Task.objects.get(title='Nueva', user=self.a)
        self.client.post(reverse('task_detail', args=[task.pk]), {'title': 'Editada'})
        self.client.post(reverse('complete_task', args=[task.pk]))
        task.refresh_from_db()
        self.assertEqual(task.title, 'Editada')
        self.assertIsNotNone(task.datecompleted)
        self.assertEqual(self.client.get(reverse('delete_task', args=[task.pk])).status_code, 405)
        self.client.post(reverse('delete_task', args=[task.pk]))
        self.assertFalse(Task.objects.filter(pk=task.pk).exists())
