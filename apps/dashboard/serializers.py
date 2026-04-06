from decimal import Decimal
from rest_framework import serializers
from apps.records.serializers import FinancialRecordListSerializer


class OverallSummarySerializer(serializers.Serializer):
    total_income = serializers.DecimalField(max_digits=14, decimal_places=2)
    total_expenses = serializers.DecimalField(max_digits=14, decimal_places=2)
    net_balance = serializers.DecimalField(max_digits=14, decimal_places=2)
    total_records = serializers.IntegerField()
    income_count = serializers.IntegerField()
    expense_count = serializers.IntegerField()
    avg_income = serializers.DecimalField(max_digits=14, decimal_places=2)
    avg_expense = serializers.DecimalField(max_digits=14, decimal_places=2)
    largest_income = serializers.DecimalField(max_digits=14, decimal_places=2)
    largest_expense = serializers.DecimalField(max_digits=14, decimal_places=2)
    smallest_income = serializers.DecimalField(max_digits=14, decimal_places=2)
    smallest_expense = serializers.DecimalField(max_digits=14, decimal_places=2)
    savings_rate = serializers.DecimalField(max_digits=6, decimal_places=2)


class PeriodSummarySerializer(serializers.Serializer):
    period = serializers.CharField()
    from_date = serializers.DateField()
    to_date = serializers.DateField()
    total_income = serializers.DecimalField(max_digits=14, decimal_places=2)
    total_expenses = serializers.DecimalField(max_digits=14, decimal_places=2)
    net_balance = serializers.DecimalField(max_digits=14, decimal_places=2)
    total_records = serializers.IntegerField()
    savings_rate = serializers.DecimalField(max_digits=6, decimal_places=2)


class CategoryEntrySerializer(serializers.Serializer):
    category = serializers.CharField()
    category_display = serializers.CharField()
    total = serializers.DecimalField(max_digits=14, decimal_places=2)
    count = serializers.IntegerField()
    avg = serializers.DecimalField(max_digits=14, decimal_places=2, required = False)
    highest = serializers.DecimalField(max_digits=14, decimal_places=2, required = False)
    lowest = serializers.DecimalField(max_digits=14, decimal_places=2, required = False)
    percentage = serializers.DecimalField(max_digits=6, decimal_places=2)


class CategoryBreakdownSerializer(serializers.Serializer):
    income_categories = CategoryEntrySerializer(many=True)
    expense_categories = CategoryEntrySerializer(many=True)


class MonthlyTrendSerializer(serializers.Serializer):
    month = serializers.CharField()
    month_display = serializers.CharField()
    income = serializers.DecimalField(max_digits=14, decimal_places=2)
    expense = serializers.DecimalField(max_digits=14, decimal_places=2)
    net = serializers.DecimalField(max_digits=14, decimal_places=2)
    income_count = serializers.IntegerField()
    expense_count = serializers.IntegerField()
    savings_rate = serializers.DecimalField(max_digits=6, decimal_places=2)


class WeeklyTrendSerializer(serializers.Serializer):
    week = serializers.CharField()
    week_start = serializers.CharField()
    income = serializers.DecimalField(max_digits=14, decimal_places=2)
    expense = serializers.DecimalField(max_digits=14, decimal_places=2)
    net = serializers.DecimalField(max_digits=14, decimal_places=2)
    income_count = serializers.IntegerField()
    expense_count = serializers.IntegerField()


class DailyTrendSerializer(serializers.Serializer):
    date = serializers.CharField()
    income = serializers.DecimalField(max_digits=14, decimal_places=2)
    expense = serializers.DecimalField(max_digits=14, decimal_places=2)
    net = serializers.DecimalField(max_digits=14, decimal_places=2)
    income_count = serializers.IntegerField()
    expense_count = serializers.IntegerField()


class YearlyComparisonSerializer(serializers.Serializer):
    year = serializers.CharField()
    income = serializers.DecimalField(max_digits=14, decimal_places=2)
    expense = serializers.DecimalField(max_digits=14, decimal_places=2)
    net = serializers.DecimalField(max_digits=14, decimal_places=2)
    income_count = serializers.IntegerField()
    expense_count = serializers.IntegerField()
    savings_rate = serializers.DecimalField(max_digits=6, decimal_places=2)


class CashFlowSerializer(serializers.Serializer):
    month = serializers.CharField()
    month_display = serializers.CharField()
    income = serializers.DecimalField(max_digits=14, decimal_places=2)
    expense = serializers.DecimalField(max_digits=14, decimal_places=2)
    net = serializers.DecimalField(max_digits=14, decimal_places=2)
    cumulative_balance = serializers.DecimalField(max_digits=14, decimal_places=2)


class RecentActivitySerializer(serializers.Serializer):
    records = FinancialRecordListSerializer(many=True)
    total_shown = serializers.IntegerField()


class TopRecordsSerializer(serializers.Serializer):
    type = serializers.CharField()
    records = FinancialRecordListSerializer(many=True)