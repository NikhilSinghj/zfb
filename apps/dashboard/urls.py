from django.urls import path
from .views import (
    CashFlowView,
    CategoryBreakdownView,
    DailyTrendsView,
    MonthlyTrendsView,
    OverallSummaryView,
    PeriodSummaryView,
    RecentActivityView,
    TopRecordsView,
    WeeklyTrendsView,
    YearlyComparisonView,
)

urlpatterns = [
    # Summary
    path("summary/", OverallSummaryView.as_view(), name="dashboard-summary"),
    path("summary/period/", PeriodSummaryView.as_view(), name="dashboard-period-summary"),

    # Categories
    path("categories/", CategoryBreakdownView.as_view(), name="dashboard-categories"),

    # Trends
    path("trends/monthly/", MonthlyTrendsView.as_view(), name="dashboard-monthly"),
    path("trends/weekly/", WeeklyTrendsView.as_view(), name="dashboard-weekly"),
    path("trends/daily/", DailyTrendsView.as_view(), name="dashboard-daily"),
    path("trends/yearly/", YearlyComparisonView.as_view(), name="dashboard-yearly"),

    # Activity
    path("recent/", RecentActivityView.as_view(), name="dashboard-recent"),
    path("top/", TopRecordsView.as_view(), name="dashboard-top"),
    path("cash-flow/", CashFlowView.as_view(), name="dashboard-cash-flow"),
]