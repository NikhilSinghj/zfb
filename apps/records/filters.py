import django_filters
from .models import FinancialRecord, TransactionType, Category


class FinancialRecordFilter(django_filters.FilterSet):
    type = django_filters.ChoiceFilter(choices=TransactionType.choices)
    category = django_filters.ChoiceFilter(choices=Category.choices)
    date_after = django_filters.DateFilter(field_name="date", lookup_expr="gte")
    date_before = django_filters.DateFilter(field_name="date", lookup_expr="lte")
    amount_min = django_filters.NumberFilter(field_name="amount", lookup_expr="gte")
    amount_max = django_filters.NumberFilter(field_name="amount", lookup_expr="lte")
    notes = django_filters.CharFilter(field_name="notes", lookup_expr="icontains")

    class Meta:
        model = FinancialRecord
        fields = ["type", "category", "date_after", "date_before", "amount_min", "amount_max", "notes"]

    @property
    def qs(self):
        parent_qs = super().qs
        request = self.request
        return parent_qs