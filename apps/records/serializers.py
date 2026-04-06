from decimal import Decimal
from rest_framework import serializers
from .models import FinancialRecord, TransactionType, Category
from apps.users.serializers import UserDetailSerializer


class FinancialRecordCreateSerializer(serializers.ModelSerializer):
    type = serializers.CharField()
    category = serializers.CharField()
    class Meta:
        model = FinancialRecord
        fields = ["id", "amount", "type", "category", "date", "notes"]
        read_only_fields = ["id"]

    def validate_amount(self, value):
        if value <= Decimal("0.00"):
            raise serializers.ValidationError("Amount must be greater than zero.")
        if value > Decimal("99999999999.99"):
            raise serializers.ValidationError("Amount exceeds the maximum allowed value.")
        return value

    def validate_type(self, value):
        if value not in TransactionType.values:
            raise serializers.ValidationError(
                f"Invalid type. Choose from: {', '.join(TransactionType.values)}"
            )
        return value

    def validate_category(self, value):
        if value not in Category.values:
            raise serializers.ValidationError(
                f"Invalid category. Choose from: {', '.join(Category.values)}"
            )
        return value

    def validate(self, attrs):
        # Cross-field validation: income categories should not be expense-only types
        income_only = {"salary", "freelance", "investment"}
        expense_only = {"food", "transport", "utilities", "healthcare", "entertainment", "rent"}

        record_type = attrs.get("type")
        category = attrs.get("category")

        if record_type == TransactionType.EXPENSE and category in income_only:
            raise serializers.ValidationError(
                {"category": f"Category '{category}' is not valid for an expense record."}
            )
        if record_type == TransactionType.INCOME and category in expense_only:
            raise serializers.ValidationError(
                {"category": f"Category '{category}' is not valid for an income record."}
            )
        return attrs

    def create(self, validated_data):
        validated_data["created_by"] = self.context["request"].user
        return super().create(validated_data)


class FinancialRecordUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinancialRecord
        fields = ["amount", "type", "category", "date", "notes"]

    def validate_amount(self, value):
        if value <= Decimal("0.00"):
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value

    def validate(self, attrs):
        # Merge with existing instance data for cross-field check
        instance = self.instance
        record_type = attrs.get("type", instance.type)
        category = attrs.get("category", instance.category)

        income_only = {"salary", "freelance", "investment"}
        expense_only = {"food", "transport", "utilities", "healthcare", "entertainment", "rent"}

        if record_type == TransactionType.EXPENSE and category in income_only:
            raise serializers.ValidationError(
                {"category": f"Category '{category}' is not valid for an expense record."}
            )
        if record_type == TransactionType.INCOME and category in expense_only:
            raise serializers.ValidationError(
                {"category": f"Category '{category}' is not valid for an income record."}
            )
        return attrs

    def update(self, instance, validated_data):
        validated_data["updated_by"] = self.context["request"].user
        return super().update(instance, validated_data)


class FinancialRecordDetailSerializer(serializers.ModelSerializer):
    created_by = UserDetailSerializer(read_only=True)
    updated_by = UserDetailSerializer(read_only=True)
    type_display = serializers.CharField(source="get_type_display", read_only=True)
    category_display = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = FinancialRecord
        fields = [
            "id", "amount", "type", "type_display",
            "category", "category_display",
            "date", "notes",
            "created_by", "updated_by",
            "created_at", "updated_at",
        ]
        read_only_fields = fields


class FinancialRecordListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list views — no nested user objects."""
    type_display = serializers.CharField(source="get_type_display", read_only=True)
    category_display = serializers.CharField(source="get_category_display", read_only=True)
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)

    class Meta:
        model = FinancialRecord
        fields = [
            "id", "amount", "type", "type_display",
            "category", "category_display",
            "date", "notes",
            "created_by_name", "created_at",
        ]
        read_only_fields = fields