import datetime
from decimal import Decimal
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.models import User, Role
from .models import FinancialRecord, TransactionType, Category


class RecordTestBase(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email="admin@test.com", password="Admin@1234", full_name="Admin", role=Role.ADMIN
        )
        self.analyst = User.objects.create_user(
            email="analyst@test.com", password="Analyst@1234", full_name="Analyst", role=Role.ANALYST
        )
        self.viewer = User.objects.create_user(
            email="viewer@test.com", password="Viewer@1234", full_name="Viewer", role=Role.VIEWER
        )
        self.record = FinancialRecord.objects.create(
            created_by=self.admin,
            amount=Decimal("5000.00"),
            type=TransactionType.INCOME,
            category=Category.SALARY,
            date=datetime.date.today(),
            notes="Monthly salary",
        )

    def _auth(self, email, password):
        res = self.client.post(reverse("login"), {"email": email, "password": password})
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['access']}")


class RecordCreateTests(RecordTestBase):
    def test_analyst_can_create_record(self):
        self._auth("analyst@test.com", "Analyst@1234")
        res = self.client.post(reverse("record-list-create"), {
            "amount": "1500.00",
            "type": "income",
            "category": "freelance",
            "date": "2025-01-15",
            "notes": "Freelance project",
        })
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["record"]["amount"], "1500.00")

    def test_viewer_cannot_create_record(self):
        self._auth("viewer@test.com", "Viewer@1234")
        res = self.client.post(reverse("record-list-create"), {
            "amount": "100.00", "type": "income", "category": "salary", "date": "2025-01-15",
        })
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_invalid_category_for_type(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.post(reverse("record-list-create"), {
            "amount": "100.00",
            "type": "expense",
            "category": "salary",   # salary is income-only
            "date": "2025-01-15",
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_negative_amount_rejected(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.post(reverse("record-list-create"), {
            "amount": "-50.00", "type": "income", "category": "salary", "date": "2025-01-15",
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)


class RecordReadTests(RecordTestBase):
    def test_viewer_can_list_records(self):
        self._auth("viewer@test.com", "Viewer@1234")
        res = self.client.get(reverse("record-list-create"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_filter_by_type(self):
        self._auth("viewer@test.com", "Viewer@1234")
        res = self.client.get(reverse("record-list-create"), {"type": "income"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        for r in res.data["results"]:
            self.assertEqual(r["type"], "income")

    def test_filter_by_date_range(self):
        self._auth("viewer@test.com", "Viewer@1234")
        res = self.client.get(reverse("record-list-create"), {
            "date_after": "2020-01-01",
            "date_before": "2030-12-31",
        })
        self.assertEqual(res.status_code, status.HTTP_200_OK)


class RecordUpdateTests(RecordTestBase):
    def test_admin_can_update_record(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.patch(
            reverse("record-detail", args=[self.record.id]),
            {"notes": "Updated notes", "amount": "5500.00"},
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["record"]["notes"], "Updated notes")

    def test_viewer_cannot_update_record(self):
        self._auth("viewer@test.com", "Viewer@1234")
        res = self.client.patch(
            reverse("record-detail", args=[self.record.id]),
            {"notes": "Hacked"},
        )
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)


class RecordDeleteRestoreTests(RecordTestBase):
    def test_admin_soft_deletes_record(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.delete(reverse("record-detail", args=[self.record.id]))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.record.refresh_from_db()
        self.assertTrue(self.record.is_deleted)
        self.assertIsNotNone(self.record.deleted_at)

    def test_soft_deleted_record_not_in_list(self):
        self.record.soft_delete(deleted_by_user=self.admin)
        self._auth("viewer@test.com", "Viewer@1234")
        res = self.client.get(reverse("record-list-create"))
        ids = [r["id"] for r in res.data["results"]]
        self.assertNotIn(str(self.record.id), ids)

    def test_analyst_cannot_delete(self):
        self._auth("analyst@test.com", "Analyst@1234")
        res = self.client.delete(reverse("record-detail", args=[self.record.id]))
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_restore_record(self):
        self.record.soft_delete(deleted_by_user=self.admin)
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.patch(reverse("record-restore", args=[self.record.id]))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.record.refresh_from_db()
        self.assertFalse(self.record.is_deleted)

    def test_admin_can_view_deleted_records(self):
        self.record.soft_delete(deleted_by_user=self.admin)
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.get(reverse("record-deleted-list"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        ids = [str(r["id"]) for r in res.data["results"]] 
        self.assertIn(str(self.record.id), ids)