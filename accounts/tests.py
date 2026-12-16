from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AuthenticationTests(TestCase):
    def test_registration_logs_in_new_user(self):
        response = self.client.post(reverse("accounts:register"), {
            "username": "newuser",
            "password1": "StrongPass!123",
            "password2": "StrongPass!123",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="newuser").exists())
        self.assertIn("_auth_user_id", self.client.session)

    def test_private_page_requires_login(self):
        response = self.client.get(reverse("dashboard:index"))
        self.assertEqual(response.status_code, 302)

# Create your tests here.
