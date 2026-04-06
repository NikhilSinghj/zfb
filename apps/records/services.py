from django.db.models import Sum, Count, Q
from django.db.models.functions import TruncMonth, TruncWeek
from decimal import Decimal
from .models import FinancialRecord, TransactionType


class FinancialRecordService:
    @staticmethod
    def get_active_queryset():
        return FinancialRecord.objects.all()

    @staticmethod
    def get_summary():
        qs = FinancialRecord.objects.filter(is_deleted=False)
        result = qs.aggregate(
            total_income=Sum("amount", filter=Q(type=TransactionType.INCOME)),
            total_expenses=Sum("amount", filter=Q(type=TransactionType.EXPENSE)),
            total_records=Count("id"),
        )
        total_income = result["total_income"] or Decimal("0.00")
        total_expenses = result["total_expenses"] or Decimal("0.00")
        return {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_balance": total_income - total_expenses,
            "total_records": result["total_records"],
        }

    @staticmethod
    def get_category_totals():
        qs = FinancialRecord.objects.active()
        return (
            qs.values("category", "type")
            .annotate(total=Sum("amount"), count=Count("id"))
            .order_by("type", "-total")
        )

    @staticmethod
    def get_monthly_trends(months=12):
        from django.utils import timezone
        import datetime

        cutoff = timezone.now().date() - datetime.timedelta(days=months * 30)
        qs = FinancialRecord.objects.active().filter(date__gte=cutoff)
        return (
            qs.annotate(month=TruncMonth("date"))
            .values("month", "type")
            .annotate(total=Sum("amount"), count=Count("id"))
            .order_by("month", "type")
        )

    @staticmethod
    def get_weekly_trends(weeks=12):
        from django.utils import timezone
        import datetime

        cutoff = timezone.now().date() - datetime.timedelta(weeks=weeks)
        qs = FinancialRecord.objects.active().filter(date__gte=cutoff)
        return (
            qs.annotate(week=TruncWeek("date"))
            .values("week", "type")
            .annotate(total=Sum("amount"), count=Count("id"))
            .order_by("week", "type")
        )

    @staticmethod
    def get_recent_records(limit=10):
        return FinancialRecord.objects.active().select_related("created_by").order_by("-date", "-created_at")[:limit]

    @staticmethod
    def soft_delete_record(record, user):
        record.soft_delete(deleted_by_user=user)
        return record