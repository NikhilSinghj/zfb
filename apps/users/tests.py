from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import User, Role


class AuthTestCase(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email="admin@test.com", password="Admin@1234", full_name="Admin", role=Role.ADMIN
        )
        self.viewer = User.objects.create_user(
            email="viewer@test.com", password="Viewer@1234", full_name="Viewer", role=Role.VIEWER
        )

    def _get_tokens(self, email, password):
        res = self.client.post(reverse("login"), {"email": email, "password": password})
        return res.data.get("access"), res.data.get("refresh")

    def test_register_success(self):
        res = self.client.post(reverse("register"), {
            "email": "new@test.com",
            "full_name": "New User",
            "password": "NewPass@123",
            "confirm_password": "NewPass@123",
        })
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.get(email="new@test.com").role, Role.VIEWER)

    def test_register_duplicate_email(self):
        res = self.client.post(reverse("register"), {
            "email": "viewer@test.com",
            "full_name": "Dup",
            "password": "Pass@1234",
            "confirm_password": "Pass@1234",
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_success(self):
        res = self.client.post(reverse("login"), {
            "email": "admin@test.com", "password": "Admin@1234"
        })
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("access", res.data)
        self.assertIn("refresh", res.data)
        self.assertEqual(res.data["user_role"], Role.ADMIN)

    def test_viewer_cannot_access_admin_user_list(self):
        access, _ = self._get_tokens("viewer@test.com", "Viewer@1234")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        res = self.client.get(reverse("admin-user-list-create"))
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_list_users(self):
        access, _ = self._get_tokens("admin@test.com", "Admin@1234")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        res = self.client.get(reverse("admin-user-list-create"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_admin_cannot_deactivate_self(self):
        access, _ = self._get_tokens("admin@test.com", "Admin@1234")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        res = self.client.delete(reverse("admin-user-detail", args=[self.admin.id]))
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_soft_delete(self):
        access, _ = self._get_tokens("admin@test.com", "Admin@1234")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        res = self.client.delete(reverse("admin-user-detail", args=[self.viewer.id]))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.viewer.refresh_from_db()
        self.assertFalse(self.viewer.is_active)

    def test_change_password_wrong_old(self):
        access, _ = self._get_tokens("viewer@test.com", "Viewer@1234")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        res = self.client.post(reverse("change-password"), {
            "old_password": "WrongPass",
            "new_password": "NewPass@123",
            "confirm_new_password": "NewPass@123",
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)