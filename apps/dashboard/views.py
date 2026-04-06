from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsAnalystOrAdmin
from apps.records.serializers import FinancialRecordListSerializer
from .serializers import (
    CategoryBreakdownSerializer,
    CashFlowSerializer,
    DailyTrendSerializer,
    MonthlyTrendSerializer,
    OverallSummarySerializer,
    PeriodSummarySerializer,
    WeeklyTrendSerializer,
    YearlyComparisonSerializer,
)
from .services import DashboardService


VALID_PERIODS = ["today", "week", "month", "quarter", "year"]


class OverallSummaryView(APIView):
    """
    GET /api/dashboard/summary/
    All roles. Returns total income, expenses, net balance,
    averages, largest/smallest entries, and savings rate.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        data = DashboardService.get_overall_summary()
        serializer = OverallSummarySerializer(data)
        return Response(serializer.data)


class PeriodSummaryView(APIView):
    """
    GET /api/dashboard/summary/period/?period=month
    All roles. period: today | week | month | quarter | year
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        period = request.query_params.get("period", "month")
        if period not in VALID_PERIODS:
            return Response(
                {
                    "detail": f"Invalid period '{period}'.",
                    "errors": {"period": [f"Choose from: {', '.join(VALID_PERIODS)}"]},
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        data = DashboardService.get_period_summary(period=period)
        serializer = PeriodSummarySerializer(data)
        return Response(serializer.data)


class CategoryBreakdownView(APIView):
    """
    GET /api/dashboard/categories/
    All roles. Returns income and expense totals broken down
    by category with percentage share and stats.
    Analyst and Admin also get avg, highest, lowest per category.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        data = DashboardService.get_category_breakdown()

        # Viewers get a simplified response — no avg/highest/lowest
        if request.user.role == "viewer":
            for group in [data["income_categories"], data["expense_categories"]]:
                for entry in group:
                    entry.pop("avg", None)
                    entry.pop("highest", None)
                    entry.pop("lowest", None)

        serializer = CategoryBreakdownSerializer(data)
        return Response(serializer.data)


class MonthlyTrendsView(APIView):
    """
    GET /api/dashboard/trends/monthly/?months=12
    All roles. Returns pivoted month-by-month income/expense/net.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            months = int(request.query_params.get("months", 12))
            if months < 1 or months > 60:
                raise ValueError
        except (ValueError, TypeError):
            return Response(
                {"detail": "Invalid 'months' parameter. Must be an integer between 1 and 60."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        data = DashboardService.get_monthly_trends(months=months)
        serializer = MonthlyTrendSerializer(data, many=True)
        return Response({"months": months, "results": serializer.data})


class WeeklyTrendsView(APIView):
    """
    GET /api/dashboard/trends/weekly/?weeks=12
    Analyst and Admin only.
    """
    permission_classes = [IsAuthenticated, IsAnalystOrAdmin]

    def get(self, request):
        try:
            weeks = int(request.query_params.get("weeks", 12))
            if weeks < 1 or weeks > 52:
                raise ValueError
        except (ValueError, TypeError):
            return Response(
                {"detail": "Invalid 'weeks' parameter. Must be an integer between 1 and 52."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        data = DashboardService.get_weekly_trends(weeks=weeks)
        serializer = WeeklyTrendSerializer(data, many=True)
        return Response({"weeks": weeks, "results": serializer.data})


class DailyTrendsView(APIView):
    """
    GET /api/dashboard/trends/daily/?days=30
    Analyst and Admin only.
    """
    permission_classes = [IsAuthenticated, IsAnalystOrAdmin]

    def get(self, request):
        try:
            days = int(request.query_params.get("days", 30))
            if days < 1 or days > 365:
                raise ValueError
        except (ValueError, TypeError):
            return Response(
                {"detail": "Invalid 'days' parameter. Must be an integer between 1 and 365."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        data = DashboardService.get_daily_trends(days=days)
        serializer = DailyTrendSerializer(data, many=True)
        return Response({"days": days, "results": serializer.data})


class YearlyComparisonView(APIView):
    """
    GET /api/dashboard/trends/yearly/
    Analyst and Admin only. Year-over-year comparison of all records.
    """
    permission_classes = [IsAuthenticated, IsAnalystOrAdmin]

    def get(self, request):
        data = DashboardService.get_yearly_comparison()
        serializer = YearlyComparisonSerializer(data, many=True)
        return Response({"results": serializer.data})


class RecentActivityView(APIView):
    """
    GET /api/dashboard/recent/?limit=10
    All roles. Returns most recent N financial records.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            limit = int(request.query_params.get("limit", 10))
            if limit < 1 or limit > 100:
                raise ValueError
        except (ValueError, TypeError):
            return Response(
                {"detail": "Invalid 'limit' parameter. Must be an integer between 1 and 100."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        records = DashboardService.get_recent_activity(limit=limit)
        return Response({
            "total_shown": len(records),
            "records": FinancialRecordListSerializer(records, many=True).data,
        })


class TopRecordsView(APIView):
    """
    GET /api/dashboard/top/?type=income&limit=5
    Analyst and Admin only. Returns highest-value records for a given type.
    """
    permission_classes = [IsAuthenticated, IsAnalystOrAdmin]

    def get(self, request):
        record_type = request.query_params.get("type", "expense")
        try:
            limit = int(request.query_params.get("limit", 5))
            if limit < 1 or limit > 50:
                raise ValueError
        except (ValueError, TypeError):
            return Response(
                {"detail": "Invalid 'limit'. Must be an integer between 1 and 50."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            records = DashboardService.get_top_records(record_type=record_type, limit=limit)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            "type": record_type,
            "records": FinancialRecordListSerializer(records, many=True).data,
        })


class CashFlowView(APIView):
    """
    GET /api/dashboard/cash-flow/?months=6
    Analyst and Admin only.
    Returns month-by-month net with running cumulative balance.
    """
    permission_classes = [IsAuthenticated, IsAnalystOrAdmin]

    def get(self, request):
        try:
            months = int(request.query_params.get("months", 6))
            if months < 1 or months > 60:
                raise ValueError
        except (ValueError, TypeError):
            return Response(
                {"detail": "Invalid 'months' parameter. Must be between 1 and 60."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        data = DashboardService.get_cash_flow_summary(months=months)
        serializer = CashFlowSerializer(data, many=True)
        return Response({"months": months, "results": serializer.data})