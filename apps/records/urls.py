from django.urls import path
from .views import (
    DeletedRecordListView,
    FinancialRecordDetailView,
    FinancialRecordListCreateView,
    RestoreRecordView,
)

urlpatterns = [
    path("", FinancialRecordListCreateView.as_view(), name="record-list-create"),
    path("<int:id>/", FinancialRecordDetailView.as_view(), name="record-detail"),
    path("deleted/", DeletedRecordListView.as_view(), name="record-deleted-list"),
    path("<int:id>/restore/", RestoreRecordView.as_view(), name="record-restore"),
]