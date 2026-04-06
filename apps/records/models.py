from django.db import models
from django.core.validators import MinValueValidator
from .managers import FinancialRecordManager
from django.utils import timezone
from apps.users.models import User


class TransactionType(models.TextChoices):
    INCOME = "income", "Income"
    EXPENSE = "expense", "Expense"


class Category(models.TextChoices):
    SALARY = "salary", "Salary"
    FREELANCE = "freelance", "Freelance"
    INVESTMENT = "investment", "Investment"
    FOOD = "food", "Food"
    TRANSPORT = "transport", "Transport"
    UTILITIES = "utilities", "Utilities"
    HEALTHCARE = "healthcare", "Healthcare"
    ENTERTAINMENT = "entertainment", "Entertainment"
    EDUCATION = "education", "Education"
    RENT = "rent", "Rent"
    TAX = "tax", "Tax"
    OTHER = "other", "Other"


class FinancialRecord(models.Model):
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name="records",
        db_index=True,
    )
    amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    type = models.CharField(max_length=10, choices=TransactionType.choices, db_index=True)
    category = models.CharField(max_length=30, choices=Category.choices, db_index=True)
    date = models.DateField(db_index=True)
    notes = models.TextField(blank=True, default="")
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    deleted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="deleted_records",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_records",
    )

    objects = FinancialRecordManager()

    class Meta:
        db_table = "financial_records"
        ordering = ["-date", "-created_at"]
        verbose_name = "Financial Record"
        verbose_name_plural = "Financial Records"
        indexes = [
            models.Index(fields=["type", "category"]),
            models.Index(fields=["date", "type"]),
            models.Index(fields=["is_deleted", "date"]),
        ]

    def __str__(self):
        return f"[{self.type.upper()}] {self.category} — {self.amount} on {self.date}"

    def soft_delete(self, deleted_by_user):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.deleted_by = deleted_by_user
        self.save(update_fields=["is_deleted", "deleted_at", "deleted_by", "updated_at"])