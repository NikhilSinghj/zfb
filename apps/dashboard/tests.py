import datetime
from decimal import Decimal
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.models import User, Role
from apps.records.models import FinancialRecord, TransactionType, Category


class DashboardTestBase(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email="admin@test.com", password="Admin@1234",
            full_name="Admin", role=Role.ADMIN,
        )
        self.analyst = User.objects.create_user(
            email="analyst@test.com", password="Analyst@1234",
            full_name="Analyst", role=Role.ANALYST,
        )
        self.viewer = User.objects.create_user(
            email="viewer@test.com", password="Viewer@1234",
            full_name="Viewer", role=Role.VIEWER,
        )
        today = datetime.date.today()

        FinancialRecord.objects.bulk_create([
            FinancialRecord(
                created_by=self.admin, amount=Decimal("10000.00"),
                type=TransactionType.INCOME, category=Category.SALARY,
                date=today, notes="Jan salary",
            ),
            FinancialRecord(
                created_by=self.admin, amount=Decimal("2000.00"),
                type=TransactionType.EXPENSE, category=Category.RENT,
                date=today, notes="Jan rent",
            ),
            FinancialRecord(
                created_by=self.analyst, amount=Decimal("500.00"),
                type=TransactionType.EXPENSE, category=Category.FOOD,
                date=today - datetime.timedelta(days=5), notes="Groceries",
            ),
            FinancialRecord(
                created_by=self.admin, amount=Decimal("3000.00"),
                type=TransactionType.INCOME, category=Category.FREELANCE,
                date=today - datetime.timedelta(days=10), notes="Project fee",
            ),
        ])

    def _auth(self, email, password):
        res = self.client.post(reverse("login"), {"email": email, "password": password})
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['access']}")


class OverallSummaryTests(DashboardTestBase):
    def test_all_roles_can_access_summary(self):
        for email, pwd in [
            ("viewer@test.com", "Viewer@1234"),
            ("analyst@test.com", "Analyst@1234"),
            ("admin@test.com", "Admin@1234"),
        ]:
            self._auth(email, pwd)
            res = self.client.get(reverse("dashboard-summary"))
            self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_summary_values_are_correct(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.get(reverse("dashboard-summary"))
        data = res.data
        self.assertEqual(Decimal(data["total_income"]), Decimal("13000.00"))
        self.assertEqual(Decimal(data["total_expenses"]), Decimal("2500.00"))
        self.assertEqual(Decimal(data["net_balance"]), Decimal("10500.00"))
        self.assertEqual(data["total_records"], 4)

    def test_savings_rate_calculated_correctly(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.get(reverse("dashboard-summary"))
        # (13000 - 2500) / 13000 * 100 = 80.77%
        self.assertAlmostEqual(float(res.data["savings_rate"]), 80.77, places=1)

    def test_unauthenticated_blocked(self):
        self.client.credentials()
        res = self.client.get(reverse("dashboard-summary"))
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)


class PeriodSummaryTests(DashboardTestBase):
    def test_valid_periods_return_200(self):
        self._auth("viewer@test.com", "Viewer@1234")
        for period in ["today", "week", "month", "quarter", "year"]:
            res = self.client.get(reverse("dashboard-period-summary"), {"period": period})
            self.assertEqual(res.status_code, status.HTTP_200_OK, msg=f"Failed for period={period}")

    def test_invalid_period_returns_400(self):
        self._auth("viewer@test.com", "Viewer@1234")
        res = self.client.get(reverse("dashboard-period-summary"), {"period": "decade"})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_period_response_has_correct_shape(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.get(reverse("dashboard-period-summary"), {"period": "month"})
        self.assertIn("from_date", res.data)
        self.assertIn("to_date", res.data)
        self.assertIn("net_balance", res.data)
        self.assertIn("savings_rate", res.data)


class CategoryBreakdownTests(DashboardTestBase):
    def test_returns_income_and_expense_categories(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.get(reverse("dashboard-categories"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("income_categories", res.data)
        self.assertIn("expense_categories", res.data)

    def test_percentages_sum_to_100(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.get(reverse("dashboard-categories"))
        income_pct = sum(float(r["percentage"]) for r in res.data["income_categories"])
        expense_pct = sum(float(r["percentage"]) for r in res.data["expense_categories"])
        self.assertAlmostEqual(income_pct, 100.0, places=0)
        self.assertAlmostEqual(expense_pct, 100.0, places=0)

    def test_viewer_does_not_see_avg_stats(self):
        self._auth("viewer@test.com", "Viewer@1234")
        res = self.client.get(reverse("dashboard-categories"))
        for entry in res.data["income_categories"] + res.data["expense_categories"]:
            self.assertNotIn("avg", entry)
            self.assertNotIn("highest", entry)
            self.assertNotIn("lowest", entry)

    def test_analyst_sees_full_stats(self):
        self._auth("analyst@test.com", "Analyst@1234")
        res = self.client.get(reverse("dashboard-categories"))
        all_entries = res.data["income_categories"] + res.data["expense_categories"]
        if all_entries:
            self.assertIn("avg", all_entries[0])
            self.assertIn("highest", all_entries[0])


class TrendTests(DashboardTestBase):
    def test_monthly_trends_accessible_to_all(self):
        self._auth("viewer@test.com", "Viewer@1234")
        res = self.client.get(reverse("dashboard-monthly"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("results", res.data)

    def test_monthly_trends_custom_months(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.get(reverse("dashboard-monthly"), {"months": 6})
        self.assertEqual(res.data["months"], 6)

    def test_invalid_months_param(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.get(reverse("dashboard-monthly"), {"months": 999})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_weekly_trends_blocked_for_viewer(self):
        self._auth("viewer@test.com", "Viewer@1234")
        res = self.client.get(reverse("dashboard-weekly"))
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_daily_trends_accessible_to_analyst(self):
        self._auth("analyst@test.com", "Analyst@1234")
        res = self.client.get(reverse("dashboard-daily"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_yearly_comparison_accessible_to_admin(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.get(reverse("dashboard-yearly"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("results", res.data)


class RecentActivityTests(DashboardTestBase):
    def test_all_roles_can_access_recent(self):
        self._auth("viewer@test.com", "Viewer@1234")
        res = self.client.get(reverse("dashboard-recent"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_default_limit_is_10(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.get(reverse("dashboard-recent"))
        self.assertLessEqual(len(res.data["records"]), 10)

    def test_custom_limit(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.get(reverse("dashboard-recent"), {"limit": 2})
        self.assertLessEqual(len(res.data["records"]), 2)

    def test_invalid_limit_rejected(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.get(reverse("dashboard-recent"), {"limit": 500})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)


class TopRecordsTests(DashboardTestBase):
    def test_top_income_records(self):
        self._auth("analyst@test.com", "Analyst@1234")
        res = self.client.get(reverse("dashboard-top"), {"type": "income", "limit": 3})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        amounts = [Decimal(r["amount"]) for r in res.data["records"]]
        self.assertEqual(amounts, sorted(amounts, reverse=True))

    def test_invalid_type_rejected(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.get(reverse("dashboard-top"), {"type": "profit"})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_viewer_blocked_from_top_records(self):
        self._auth("viewer@test.com", "Viewer@1234")
        res = self.client.get(reverse("dashboard-top"))
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)


class CashFlowTests(DashboardTestBase):
    def test_cash_flow_has_cumulative_balance(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.get(reverse("dashboard-cash-flow"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        for entry in res.data["results"]:
            self.assertIn("cumulative_balance", entry)

    def test_cumulative_balance_is_running_total(self):
        self._auth("admin@test.com", "Admin@1234")
        res = self.client.get(reverse("dashboard-cash-flow"))
        results = res.data["results"]
        if len(results) >= 2:
            # Each cumulative must be >= or <= previous depending on net
            prev = Decimal(results[0]["cumulative_balance"])
            for entry in results[1:]:
                curr = Decimal(entry["cumulative_balance"])
                net = Decimal(entry["net"])
                self.assertAlmostEqual(float(curr - prev), float(net), places=2)
                prev = curr

    def test_viewer_blocked_from_cash_flow(self):
        self._auth("viewer@test.com", "Viewer@1234")
        res = self.client.get(reverse("dashboard-cash-flow"))
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)