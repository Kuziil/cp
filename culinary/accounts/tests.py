from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .models import User


class UserTests(SimpleTestCase):
    def test_chef_is_unconfirmed_by_default(self):
        chef = User(role=User.Role.CHEF)

        self.assertFalse(chef.is_confirmed)
        self.assertFalse(chef.is_confirmed_chef)

    def test_chef_access_requires_both_role_and_confirmation(self):
        for role in User.Role:
            for is_confirmed in (False, True):
                with self.subTest(role=role, is_confirmed=is_confirmed):
                    user = User(role=role, is_confirmed=is_confirmed)
                    self.assertEqual(
                        user.is_confirmed_chef,
                        role == User.Role.CHEF and is_confirmed,
                    )


class ChefApprovalTests(TestCase):
    def test_public_registration_cannot_confirm_chef(self):
        password = "Approval-test!9276"
        response = self.client.post(
            reverse("register"),
            {
                "username": "new_chef",
                "email": "new-chef@example.com",
                "role": User.Role.CHEF,
                "password1": password,
                "password2": password,
                "is_confirmed": "on",
            },
        )

        self.assertRedirects(response, reverse("login"))
        chef = User.objects.get(username="new_chef")
        self.assertEqual(chef.role, User.Role.CHEF)
        self.assertFalse(chef.is_confirmed)

    def test_admin_can_confirm_chef(self):
        admin = User.objects.create_superuser(username="admin")
        chef = User.objects.create_user(username="pending_chef", role=User.Role.CHEF)
        self.client.force_login(admin)
        change_url = reverse("admin:accounts_user_change", args=[chef.pk])

        response = self.client.get(change_url)
        self.assertContains(response, 'name="is_confirmed"')

        response = self.client.post(
            change_url,
            {
                "username": chef.username,
                "role": chef.role,
                "is_active": "on",
                "is_confirmed": "on",
                "date_joined_0": chef.date_joined.strftime("%Y-%m-%d"),
                "date_joined_1": chef.date_joined.strftime("%H:%M:%S"),
                "_save": "Save",
            },
        )

        self.assertRedirects(response, reverse("admin:accounts_user_changelist"))
        chef.refresh_from_db()
        self.assertTrue(chef.is_confirmed_chef)
