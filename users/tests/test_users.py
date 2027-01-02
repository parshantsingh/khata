from django.contrib.auth import authenticate
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from users.models import User

PASSWORD = "a-long-test-password"


class UserManagerTests(TestCase):
    def test_create_user_saves_lowercase_email_and_hashed_password(self):
        user = User.objects.create_user("Ravi@Shop.com", PASSWORD)

        self.assertEqual(user.email, "ravi@shop.com")
        self.assertNotEqual(user.password, PASSWORD)
        self.assertTrue(user.check_password(PASSWORD))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_create_user_needs_an_email(self):
        with self.assertRaises(ValueError):
            User.objects.create_user("", PASSWORD)

    def test_create_superuser_has_full_access(self):
        user = User.objects.create_superuser("owner@khata.test", PASSWORD)

        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)

    def test_superuser_cannot_be_created_without_staff_access(self):
        with self.assertRaises(ValueError):
            User.objects.create_superuser("owner@khata.test", PASSWORD, is_staff=False)


class EmailRuleTests(TestCase):
    def test_same_email_with_capital_letters_is_refused(self):
        User.objects.create_user("ravi@shop.com", PASSWORD)

        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user("RAVI@shop.com", PASSWORD)

    def test_database_refuses_capital_letters(self):
        # bulk_create skips our manager, so only the database rule can stop this
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.bulk_create([User(email="Ravi@Shop.com")])


class LoginTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("ravi@shop.com", PASSWORD)

    def test_login_ignores_capital_letters(self):
        self.assertEqual(authenticate(username="RAVI@Shop.com", password=PASSWORD), self.user)

    def test_inactive_user_cannot_log_in(self):
        self.user.is_active = False
        self.user.save()

        self.assertIsNone(authenticate(username="ravi@shop.com", password=PASSWORD))


class UserAdminTests(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_superuser("owner@khata.test", PASSWORD))

    def test_list_and_edit_pages_open(self):
        user = User.objects.get()

        self.assertEqual(self.client.get(reverse("admin:users_user_changelist")).status_code, 200)
        edit_page = reverse("admin:users_user_change", args=[user.pk])
        self.assertEqual(self.client.get(edit_page).status_code, 200)

    def test_admin_can_add_a_user(self):
        response = self.client.post(
            reverse("admin:users_user_add"),
            {
                "email": "Ravi@Shop.com",
                "full_name": "Ravi Kumar",
                "usable_password": "true",
                "password1": PASSWORD,
                "password2": PASSWORD,
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(email="ravi@shop.com").exists())
