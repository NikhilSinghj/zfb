import django
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from data.seed_users import seed_users
from data.seed_records_data import seed_financial_records

if __name__ == "__main__":
    print("Seeding started...")
    seed_users()
    seed_financial_records(150)
    print("Done!")