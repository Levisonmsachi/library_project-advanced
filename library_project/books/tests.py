from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class LogoutTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username='testuser', password='pass12345')

    def test_logout_requires_post(self):
        """Logout via GET should not log the user out (safety)."""
        self.client.login(username='testuser', password='pass12345')

        response = self.client.get(reverse('logout'))
        # Django typically redirects on logout endpoints; regardless,
        # user should still be authenticated if GET is disallowed.
        self.assertTrue('_auth_user_id' in self.client.session)
        self.assertIn(response.status_code, (200, 302, 405))

    def test_logout_via_post_logs_out(self):
        self.client.login(username='testuser', password='pass12345')

        response = self.client.post(reverse('logout'), follow=True)

        self.assertFalse('_auth_user_id' in self.client.session)
        self.assertEqual(response.status_code, 200)
