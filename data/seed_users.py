from django.contrib.auth import get_user_model
from apps.users.models import Role

User = get_user_model()


def seed_users():
    users = []

    # Create Viewer Users
    for i in range(1, 11):
        email = f"user{i}@example.com"

        if User.objects.filter(email=email).exists():
            print(f"Skipping {email} (already exists)")
            continue

        user = User.objects.create_user(
            email=email,
            password="Viewer@123",
            full_name=f"User {i}",
            role=Role.VIEWER
        )

        users.append(user)

    # Create Admin User
    admin_email = "admin@example.com"
    if not User.objects.filter(email=admin_email).exists():
        admin_user = User.objects.create_superuser(
            email=admin_email,
            password="Admin@123",
            full_name="Admin User"
        )
        users.append(admin_user)
        print("Admin user created")
    else:
        print("Admin already exists")

    # Create Analyst User
    analyst_email = "analyst@example.com"
    if not User.objects.filter(email=analyst_email).exists():
        analyst_user = User.objects.create_user(
            email=analyst_email,
            password="Analyst@123",
            full_name="Analyst User",
            role=Role.ANALYST
        )
        users.append(analyst_user)
        print("Analyst user created")
    else:
        print("Analyst already exists")

    print(f"\n {len(users)} users created successfully!")