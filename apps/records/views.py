from rest_framework import generics, status, filters
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from core.permissions import IsAdmin, IsAnalystOrAdmin
from .filters import FinancialRecordFilter
from .models import FinancialRecord
from .serializers import (
    FinancialRecordCreateSerializer,
    FinancialRecordDetailSerializer,
    FinancialRecordListSerializer,
    FinancialRecordUpdateSerializer,
)
from .services import FinancialRecordService


class FinancialRecordListCreateView(generics.ListCreateAPIView):
    """
    GET  — All roles can list records (with filters, search, ordering, pagination).
    POST — Analyst and Admin only.
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = FinancialRecordFilter
    search_fields = ["notes", "category"]
    ordering_fields = ["date", "amount", "created_at", "category", "type"]
    ordering = ["-date"]

    def get_queryset(self):
        return FinancialRecordService.get_active_queryset().select_related("created_by")

    def get_serializer_class(self):
        if self.request.method == "POST":
            return FinancialRecordCreateSerializer
        return FinancialRecordListSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated(), IsAnalystOrAdmin()]
        return [IsAuthenticated()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        record = serializer.save()
        return Response(
            {
                "message": "Financial record created successfully.",
                "record": FinancialRecordDetailSerializer(record).data,
            },
            status=status.HTTP_201_CREATED,
        )


class FinancialRecordDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    — All authenticated users.
    PATCH  — Analyst and Admin only.
    DELETE — Admin only (soft delete).
    """
    permission_classes = [IsAuthenticated]
    lookup_field = "id"

    def get_queryset(self):
        return FinancialRecordService.get_active_queryset().select_related(
            "created_by", "updated_by"
        )

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return FinancialRecordUpdateSerializer
        return FinancialRecordDetailSerializer

    def get_permissions(self):
        if self.request.method in ["PUT", "PATCH"]:
            return [IsAuthenticated(), IsAnalystOrAdmin()]
        if self.request.method == "DELETE":
            return [IsAuthenticated(), IsAdmin()]
        return [IsAuthenticated()]

    def update(self, request, *args, **kwargs):
        kwargs["partial"] = True  # always partial — PATCH only
        instance = self.get_object()
        serializer = self.get_serializer(
            instance, data=request.data, partial=True, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        record = serializer.save()
        return Response(
            {
                "message": "Record updated successfully.",
                "record": FinancialRecordDetailSerializer(record).data,
            }
        )

    def destroy(self, request, *args, **kwargs):
        record = self.get_object()
        FinancialRecordService.soft_delete_record(record, user=request.user)
        return Response(
            {"message": f"Record '{record.id}' has been soft-deleted."},
            status=status.HTTP_200_OK,
        )


class DeletedRecordListView(generics.ListAPIView):
    """Admin only — view all soft-deleted records for audit purposes."""
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = FinancialRecordListSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = ["deleted_at", "date", "amount"]
    ordering = ["-deleted_at"]

    def get_queryset(self):
        return FinancialRecord.objects.deleted_only().select_related(
            "created_by", "deleted_by"
        )


class RestoreRecordView(generics.UpdateAPIView):
    """Admin only — restore a soft-deleted record."""
    permission_classes = [IsAuthenticated, IsAdmin]
    lookup_field = "id"

    def get_queryset(self):
        return FinancialRecord.objects.deleted_only()

    def update(self, request, *args, **kwargs):
        record = self.get_object()
        record.is_deleted = False
        record.deleted_at = None
        record.deleted_by = None
        record.save(update_fields=["is_deleted", "deleted_at", "deleted_by", "updated_at"])
        return Response(
            {
                "message": f"Record '{record.id}' has been restored.",
                "record": FinancialRecordDetailSerializer(record).data,
            },
            status=status.HTTP_200_OK,
        )
