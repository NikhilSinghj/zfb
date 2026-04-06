import datetime
from decimal import Decimal
from django.db.models import Sum, Count, Avg, Max, Min, Q
from django.db.models.functions import TruncMonth, TruncWeek, TruncDay, ExtractMonth, ExtractYear
from django.utils import timezone

from apps.records.models import FinancialRecord, TransactionType, Category


class DashboardService:
    """
    All aggregation and analytics logic lives here.
    Views are thin wrappers — they only call these methods and serialize results.
    """

    # ── Core Summary ─────────────────────────────────────────────────────────

    @staticmethod
    def get_overall_summary():
        qs = FinancialRecord.objects.active()
        result = qs.aggregate(
            total_income=Sum("amount", filter=Q(type=TransactionType.INCOME)),
            total_expenses=Sum("amount", filter=Q(type=TransactionType.EXPENSE)),
            total_records=Count("id"),
            avg_income=Avg("amount", filter=Q(type=TransactionType.INCOME)),
            avg_expense=Avg("amount", filter=Q(type=TransactionType.EXPENSE)),
            largest_income=Max("amount", filter=Q(type=TransactionType.INCOME)),
            largest_expense=Max("amount", filter=Q(type=TransactionType.EXPENSE)),
            smallest_income=Min("amount", filter=Q(type=TransactionType.INCOME)),
            smallest_expense=Min("amount", filter=Q(type=TransactionType.EXPENSE)),
            income_count=Count("id", filter=Q(type=TransactionType.INCOME)),
            expense_count=Count("id", filter=Q(type=TransactionType.EXPENSE)),
        )

        total_income = result["total_income"] or Decimal("0.00")
        total_expenses = result["total_expenses"] or Decimal("0.00")

        return {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_balance": total_income - total_expenses,
            "total_records": result["total_records"],
            "income_count": result["income_count"],
            "expense_count": result["expense_count"],
            "avg_income": result["avg_income"] or Decimal("0.00"),
            "avg_expense": result["avg_expense"] or Decimal("0.00"),
            "largest_income": result["largest_income"] or Decimal("0.00"),
            "largest_expense": result["largest_expense"] or Decimal("0.00"),
            "smallest_income": result["smallest_income"] or Decimal("0.00"),
            "smallest_expense": result["smallest_expense"] or Decimal("0.00"),
            "savings_rate": DashboardService._calculate_savings_rate(
                total_income, total_expenses
            ),
        }

    @staticmethod
    def _calculate_savings_rate(total_income, total_expenses):
        if total_income == Decimal("0.00"):
            return Decimal("0.00")
        rate = ((total_income - total_expenses) / total_income) * 100
        return round(rate, 2)

    # ── Period-based Summary ──────────────────────────────────────────────────

    @staticmethod
    def get_period_summary(period: str = "month"):
        """
        period: 'today' | 'week' | 'month' | 'quarter' | 'year'
        Returns summary restricted to that time window.
        """
        today = timezone.now().date()

        date_filters = {
            "today": today,
            "week": today - datetime.timedelta(days=7),
            "month": today - datetime.timedelta(days=30),
            "quarter": today - datetime.timedelta(days=90),
            "year": today - datetime.timedelta(days=365),
        }

        if period not in date_filters:
            raise ValueError(f"Invalid period '{period}'. Choose from: {', '.join(date_filters)}")

        start_date = date_filters[period]
        qs = FinancialRecord.objects.active().filter(date__gte=start_date)

        result = qs.aggregate(
            total_income=Sum("amount", filter=Q(type=TransactionType.INCOME)),
            total_expenses=Sum("amount", filter=Q(type=TransactionType.EXPENSE)),
            total_records=Count("id"),
        )

        total_income = result["total_income"] or Decimal("0.00")
        total_expenses = result["total_expenses"] or Decimal("0.00")

        return {
            "period": period,
            "from_date": start_date,
            "to_date": today,
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_balance": total_income - total_expenses,
            "total_records": result["total_records"],
            "savings_rate": DashboardService._calculate_savings_rate(
                total_income, total_expenses
            ),
        }

    # ── Category Analytics ────────────────────────────────────────────────────

    @staticmethod
    def get_category_breakdown():
        qs = FinancialRecord.objects.active()

        rows = (
            qs.values("category", "type")
            .annotate(
                total=Sum("amount"),
                count=Count("id"),
                avg=Avg("amount"),
                highest=Max("amount"),
                lowest=Min("amount"),
            )
            .order_by("type", "-total")
        )

        income_categories = []
        expense_categories = []

        for row in rows:
            entry = {
                "category": row["category"],
                "category_display": dict(Category.choices).get(row["category"], row["category"]),
                "total": row["total"] or Decimal("0.00"),
                "count": row["count"],
                "avg": row["avg"] or Decimal("0.00"),
                "highest": row["highest"] or Decimal("0.00"),
                "lowest": row["lowest"] or Decimal("0.00"),
            }
            if row["type"] == TransactionType.INCOME:
                income_categories.append(entry)
            else:
                expense_categories.append(entry)

        # Compute percentage share within each group
        total_income = sum(r["total"] for r in income_categories) or Decimal("1")
        total_expense = sum(r["total"] for r in expense_categories) or Decimal("1")

        for row in income_categories:
            row["percentage"] = round((row["total"] / total_income) * 100, 2)
        for row in expense_categories:
            row["percentage"] = round((row["total"] / total_expense) * 100, 2)

        return {
            "income_categories": income_categories,
            "expense_categories": expense_categories,
        }

    # ── Monthly Trends ────────────────────────────────────────────────────────

    @staticmethod
    def get_monthly_trends(months: int = 12):
        cutoff = timezone.now().date() - datetime.timedelta(days=months * 30)
        qs = FinancialRecord.objects.active().filter(date__gte=cutoff)

        rows = (
            qs.annotate(month=TruncMonth("date"))
            .values("month", "type")
            .annotate(total=Sum("amount"), count=Count("id"))
            .order_by("month", "type")
        )

        # Pivot into month -> {income, expense, net} structure
        monthly_map = {}
        for row in rows:
            month_key = row["month"].strftime("%Y-%m")
            if month_key not in monthly_map:
                monthly_map[month_key] = {
                    "month": month_key,
                    "month_display": row["month"].strftime("%B %Y"),
                    "income": Decimal("0.00"),
                    "expense": Decimal("0.00"),
                    "income_count": 0,
                    "expense_count": 0,
                }
            if row["type"] == TransactionType.INCOME:
                monthly_map[month_key]["income"] = row["total"]
                monthly_map[month_key]["income_count"] = row["count"]
            else:
                monthly_map[month_key]["expense"] = row["total"]
                monthly_map[month_key]["expense_count"] = row["count"]

        results = sorted(monthly_map.values(), key=lambda x: x["month"])
        for entry in results:
            entry["net"] = entry["income"] - entry["expense"]
            entry["savings_rate"] = DashboardService._calculate_savings_rate(
                entry["income"], entry["expense"]
            )

        return results

    # ── Weekly Trends ─────────────────────────────────────────────────────────

    @staticmethod
    def get_weekly_trends(weeks: int = 12):
        cutoff = timezone.now().date() - datetime.timedelta(weeks=weeks)
        qs = FinancialRecord.objects.active().filter(date__gte=cutoff)

        rows = (
            qs.annotate(week=TruncWeek("date"))
            .values("week", "type")
            .annotate(total=Sum("amount"), count=Count("id"))
            .order_by("week", "type")
        )

        weekly_map = {}
        for row in rows:
            week_key = row["week"].strftime("%Y-W%W")
            if week_key not in weekly_map:
                weekly_map[week_key] = {
                    "week": week_key,
                    "week_start": row["week"].strftime("%Y-%m-%d"),
                    "income": Decimal("0.00"),
                    "expense": Decimal("0.00"),
                    "income_count": 0,
                    "expense_count": 0,
                }
            if row["type"] == TransactionType.INCOME:
                weekly_map[week_key]["income"] = row["total"]
                weekly_map[week_key]["income_count"] = row["count"]
            else:
                weekly_map[week_key]["expense"] = row["total"]
                weekly_map[week_key]["expense_count"] = row["count"]

        results = sorted(weekly_map.values(), key=lambda x: x["week"])
        for entry in results:
            entry["net"] = entry["income"] - entry["expense"]

        return results

    # ── Daily Trends ──────────────────────────────────────────────────────────

    @staticmethod
    def get_daily_trends(days: int = 30):
        cutoff = timezone.now().date() - datetime.timedelta(days=days)
        qs = FinancialRecord.objects.active().filter(date__gte=cutoff)

        rows = (
            qs.annotate(day=TruncDay("date"))
            .values("day", "type")
            .annotate(total=Sum("amount"), count=Count("id"))
            .order_by("day", "type")
        )

        daily_map = {}
        for row in rows:
            day_key = row["day"].strftime("%Y-%m-%d")
            if day_key not in daily_map:
                daily_map[day_key] = {
                    "date": day_key,
                    "income": Decimal("0.00"),
                    "expense": Decimal("0.00"),
                    "income_count": 0,
                    "expense_count": 0,
                }
            if row["type"] == TransactionType.INCOME:
                daily_map[day_key]["income"] = row["total"]
                daily_map[day_key]["income_count"] = row["count"]
            else:
                daily_map[day_key]["expense"] = row["total"]
                daily_map[day_key]["expense_count"] = row["count"]

        results = sorted(daily_map.values(), key=lambda x: x["date"])
        for entry in results:
            entry["net"] = entry["income"] - entry["expense"]

        return results

    # ── Year-over-Year Comparison ─────────────────────────────────────────────

    @staticmethod
    def get_yearly_comparison():
        qs = FinancialRecord.objects.active()

        rows = (
            qs.annotate(year=ExtractYear("date"))
            .values("year", "type")
            .annotate(total=Sum("amount"), count=Count("id"))
            .order_by("year", "type")
        )

        yearly_map = {}
        for row in rows:
            year = str(row["year"])
            if year not in yearly_map:
                yearly_map[year] = {
                    "year": year,
                    "income": Decimal("0.00"),
                    "expense": Decimal("0.00"),
                    "income_count": 0,
                    "expense_count": 0,
                }
            if row["type"] == TransactionType.INCOME:
                yearly_map[year]["income"] = row["total"]
                yearly_map[year]["income_count"] = row["count"]
            else:
                yearly_map[year]["expense"] = row["total"]
                yearly_map[year]["expense_count"] = row["count"]

        results = sorted(yearly_map.values(), key=lambda x: x["year"])
        for entry in results:
            entry["net"] = entry["income"] - entry["expense"]
            entry["savings_rate"] = DashboardService._calculate_savings_rate(
                entry["income"], entry["expense"]
            )

        return results

    # ── Recent Activity ───────────────────────────────────────────────────────

    @staticmethod
    def get_recent_activity(limit: int = 10):
        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100.")
        return (
            FinancialRecord.objects.active()
            .select_related("created_by")
            .order_by("-date", "-created_at")[:limit]
        )

    # ── Top Records ───────────────────────────────────────────────────────────

    @staticmethod
    def get_top_records(record_type: str, limit: int = 5):
        if record_type not in TransactionType.values:
            raise ValueError(f"Invalid type. Choose from: {', '.join(TransactionType.values)}")
        return (
            FinancialRecord.objects.active()
            .filter(type=record_type)
            .select_related("created_by")
            .order_by("-amount")[:limit]
        )

    # ── Cash Flow ─────────────────────────────────────────────────────────────

    @staticmethod
    def get_cash_flow_summary(months: int = 6):
        """
        Returns month-by-month cumulative net balance — useful for
        a running balance / cash flow chart on the frontend.
        """
        trends = DashboardService.get_monthly_trends(months=months)
        cumulative = Decimal("0.00")
        for entry in trends:
            cumulative += entry["net"]
            entry["cumulative_balance"] = cumulative
        return trends