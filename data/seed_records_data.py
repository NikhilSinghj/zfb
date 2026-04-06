import random
from datetime import datetime, timedelta
from django.contrib.auth import get_user_model
from apps.records.models import FinancialRecord, TransactionType, Category

User = get_user_model()

def random_date():
    start = datetime(2025, 11, 1)
    end = datetime(2026, 4, 6)
    return start + timedelta(days=random.randint(0, (end - start).days))

def seed_financial_records(n=120):
    users = list(User.objects.all())
    if not users:
        print("No users found. Create users first.")
        return

    categories = [c[0] for c in Category.choices]
    types = [t[0] for t in TransactionType.choices]

    records = []

    for _ in range(n):
        user = random.choice(users)
        t_type = random.choice(types)

        # smart category mapping
        if t_type == "income":
            category = random.choice(["salary", "freelance", "investment"])
        else:
            category = random.choice(categories)

        record = FinancialRecord(
            created_by=user,
            amount=round(random.uniform(50, 50000), 2),
            type=t_type,
            category=category,
            date=random_date().date(),
            notes=random.choice([
                "Monthly transaction",
                "Payment received",
                "Grocery shopping",
                "Online purchase",
                "Utility bill",
                "Investment return",
                "Dining out",
                "Transport expense"
            ]),
        )
        records.append(record)

    FinancialRecord.objects.bulk_create(records)
    print(f"{n} records inserted successfully!")
