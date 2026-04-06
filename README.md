# Finance Dashboard Backend

A Django-based backend for a comprehensive finance dashboard system with role-based access control, financial record management, advanced analytics, and secure JWT authentication.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | Django 5.2.0 |
| API Framework | Django REST Framework 3.17.1 |
| Authentication | JWT (djangorestframework-simplejwt 5.5.1) |
| Database | SQLite (development), MySQL 8 (production-ready) |
| Access Control | Custom RBAC via permissions module |
| API Style | RESTful JSON endpoints |
| Filtering | django-filter 25.2 |
| CORS | django-cors-headers 4.9.0 |

## Project Structure

```
finance_dashboard/
├── config/                      # Django project settings and URLs
│   ├── asgi.py
│   ├── wsgi.py
│   ├── urls.py
│   └── settings/
│       ├── base.py             # Shared settings
│       ├── development.py       # Development overrides
│       └── production.py        # Production settings
├── apps/                        # Application modules
│   ├── users/                  # User management & authentication
│   │   ├── models.py           # User model with roles
│   │   ├── views.py            # Auth, registration, profile endpoints
│   │   ├── serializers.py      # Input/output serializers
│   │   ├── permissions.py      # Custom role-based permissions
│   │   ├── urls.py
│   │   └── migrations/
│   ├── records/                # Financial records (transactions)
│   │   ├── models.py           # FinancialRecord, TransactionType, Category
│   │   ├── views.py            # CRUD endpoints with soft delete
│   │   ├── serializers.py      # Nested serializers for records
│   │   ├── services.py         # Business logic layer
│   │   ├── filters.py          # Advanced filtering
│   │   ├── managers.py         # Custom QuerySet managers
│   │   ├── querysets.py        # Reusable query logic
│   │   ├── urls.py
│   │   └── migrations/
│   └── dashboard/              # Analytics & reporting
│       ├── models.py           # Cache models (if needed)
│       ├── views.py            # Summary, trends, categories endpoints
│       ├── serializers.py      # Response serializers
│       ├── services.py         # Analytics calculations
│       ├── urls.py
│       └── migrations/
├── core/                        # Shared utilities & base classes
│   ├── exceptions.py           # Custom exception classes
│   └── permissions.py          # Role-based permission decorators
├── data/                        # Data management & seeding
│   ├── seed_users.py          # Initial user setup
│   └── seed_records_data.py   # Sample financial records
├── manage.py                    # Django management command
├── requirements.txt             # Python package dependencies
├── db.sqlite3                   # SQLite database (development)
└── README.md
```

## Quick Start

###  Create and activate virtual environment

```bash
python3 -m venv env

source env/bin/activate
```

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Database

#### Development (SQLite)
No additional configuration needed; SQLite is already set up.

#### Production (MySQL)
Update `config/settings/production.py` with your database credentials:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'finance_db',
        'USER': 'your_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### 3. Run Migrations

```bash
python manage.py migrate
```

### 4. Create Superuser (Admin)

```bash
python manage.py createsuperuser
```

### 5. Seed Sample Data

Populate the database with sample users and transactions (optional):

```bash
python seed_data.py
```

This creates:
- 1 Admin user
- 1 Analyst user  
- some Viewer user
- 150 sample financial records across different categories

### 6. Start Development Server

```bash
python manage.py runserver
```

Server runs at `http://localhost:8000` by default.

## Roles & Permissions

The system uses three role-based permission levels:

| Action | Viewer | Analyst | Admin |
|--------|--------|---------|-------|
| View own profile | ✓ | ✓ | ✓ |
| View all financial records | ✓ | ✓ | ✓ |
| Create / update records | ✗ | ✓ | ✓ |
| Delete records (soft) | ✗ | ✗ | ✓ |
| Access dashboard summary | ✓ | ✓ | ✓ |
| View category breakdown | ✓ | ✓ | ✓ |
| View trends (monthly/weekly) | ✗ | ✓ | ✓ |
| Access user management | ✗ | ✗ | ✓ |
| Change own password | ✓ | ✓ | ✓ |

## API Reference

All endpoints accept and return JSON. Authentication uses JWT tokens via HTTP (`Authorization: Bearer <token>`).

### Authentication

#### POST /api/v1/users/register/
Public endpoint. Create a new user account (defaults to Viewer role).

**Request:**
```json
{
  "email": "john@example.com",
  "password": "securepass123",
  "full_name": "John Doe"
}
```

**Response (201 Created):**
```json
{
  "message": "Account created successfully.",
  "user": {
    "id": 3,
    "email": "john@example.com",
    "full_name": "John Doe",
    "role": "viewer"
  }
}
```

#### POST /api/v1/users/login/
Authenticate and receive JWT tokens.

**Request:**
```json
{
  "email": "admin@example.com",
  "password": "admin123"
}
```

**Response (200 OK):**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "email": "admin@example.com",
    "full_name": "Admin User",
    "role": "admin"
  }
}
```

#### POST /api/v1/users/refresh-token/
Refresh expired access token using refresh token.

**Request:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response (200 OK):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

#### POST /api/v1/users/logout/
Blacklist refresh token and log out. Requires authentication.

**Request:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response (200 OK):**
```json
{
  "message": "Logged out successfully."
}
```

#### GET /api/v1/users/me/
Retrieve authenticated user's profile. Requires authentication.

**Response (200 OK):**
```json
{
  "id": 1,
  "email": "admin@example.com",
  "full_name": "Admin User",
  "role": "admin",
  "date_joined": "2024-01-01T10:00:00Z",
  "last_login": "2024-04-06T15:30:00Z"
}
```

#### PATCH /api/v1/users/me/
Update authenticated user's profile (full_name only). Requires authentication.

**Request:**
```json
{
  "full_name": "John Updated"
}
```

**Response (200 OK):**
```json
{
  "id": 3,
  "email": "john@example.com",
  "full_name": "John Updated",
  "role": "viewer"
}
```

#### POST /api/v1/users/me/change-password/
Change authenticated user's password. Requires authentication.

**Request:**
```json
{
  "old_password": "currentpass123",
  "new_password": "newpass456",
  "confirm_password": "newpass456"
}
```

**Response (200 OK):**
```json
{
  "message": "Password changed successfully."
}
```

### User Management (Admin Only)

#### GET /api/v1/users/users/
List all users. Admin only.

**Query Parameters:**
| Param | Description | Example |
|-------|-------------|---------|
| search | Search by email or full_name | ?search=john |
| role | Filter by role | ?role=analyst |
| is_active | Filter active status | ?is_active=true |
| page | Page number | ?page=2 |
| page_size | Results per page (max 100) | ?page_size=20 |

**Response (200 OK):**
```json
{
  "count": 5,
  "next": "http://localhost:8000/api/v1/users/users/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "email": "admin@example.com",
      "full_name": "Admin User",
      "role": "admin",
      "is_active": true,
      "date_joined": "2024-01-01T10:00:00Z"
    }
  ]
}
```

#### POST /api/v1/users/users/
Create a new user. Admin only.

**Request:**
```json
{
  "email": "analyst@example.com",
  "password": "pass123",
  "full_name": "Jane Analyst",
  "role": "analyst",
  "is_active": true
}
```

**Response (201 Created):**
```json
{
  "id": 4,
  "email": "analyst@example.com",
  "full_name": "Jane Analyst",
  "role": "analyst",
  "is_active": true,
  "date_joined": "2024-04-06T10:00:00Z"
}
```

#### GET /api/v1/users/users/{id}/
Get a specific user by ID. Admin only.

**Response (200 OK):**
```json
{
  "id": 1,
  "email": "admin@example.com",
  "full_name": "Admin User",
  "role": "admin",
  "is_active": true,
  "date_joined": "2024-01-01T10:00:00Z",
  "last_login": "2024-04-06T15:30:00Z"
}
```

#### PUT /api/v1/users/users/{id}/
Update a user. Admin only. All fields optional.

**Request:**
```json
{
  "role": "viewer",
  "is_active": false
}
```

**Response (200 OK):**
```json
{
  "id": 4,
  "email": "analyst@example.com",
  "full_name": "Jane Analyst",
  "role": "viewer",
  "is_active": false
}
```

#### DELETE /api/v1/users/users/{id}/
Soft delete a user (deactivate). Admin only.

**Response (204 No Content)**

### Financial Records

#### GET /api/v1/records/
List financial records with advanced filtering and pagination. All authenticated users.

**Query Parameters:**
| Param | Description | Example |
|-------|-------------|---------|
| type | Filter by type | ?type=income |
| category | Filter by category | ?category=salary |
| start_date | Filter from date | ?start_date=2024-01-01 |
| end_date | Filter until date | ?end_date=2024-12-31 |
| search | Search in notes & category | ?search=salary |
| ordering | Sort by field | ?ordering=-date (desc) |
| page | Page number | ?page=2 |
| page_size | Results per page (max 100) | ?page_size=25 |

**Response (200 OK):**
```json
{
  "count": 20,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "amount": "85000.00",
      "type": "income",
      "category": "salary",
      "date": "2024-04-01",
      "notes": "April salary",
      "created_by": {
        "id": 1,
        "full_name": "Admin User"
      },
      "created_at": "2024-04-01T09:00:00Z"
    }
  ]
}
```

#### POST /api/v1/records/
Create a financial record. Analyst and Admin only.

**Request:**
```json
{
  "amount": "15000.00",
  "type": "expense",
  "category": "rent",
  "date": "2024-04-05",
  "notes": "Monthly rent payment"
}
```

**Response (201 Created):**
```json
{
  "message": "Financial record created successfully.",
  "record": {
    "id": 21,
    "amount": "15000.00",
    "type": "expense",
    "category": "rent",
    "date": "2024-04-05",
    "notes": "Monthly rent payment",
    "created_by": {
      "id": 2,
      "full_name": "Analyst User"
    },
    "created_at": "2024-04-06T10:00:00Z"
  }
}
```

#### GET /api/v1/records/{id}/
Retrieve a specific financial record. All authenticated users.

**Response (200 OK):**
```json
{
  "id": 1,
  "amount": "85000.00",
  "type": "income",
  "category": "salary",
  "date": "2024-04-01",
  "notes": "April salary",
  "created_by": {
    "id": 1,
    "full_name": "Admin User"
  },
  "created_at": "2024-04-01T09:00:00Z",
  "updated_by": null,
  "updated_at": "2024-04-01T09:00:00Z"
}
```

#### PATCH /api/v1/records/{id}/
Update a financial record. Analyst and Admin only. All fields optional.

**Request:**
```json
{
  "amount": "87000.00",
  "notes": "April salary - bonus included"
}
```

**Response (200 OK):**
```json
{
  "message": "Record updated successfully.",
  "record": {
    "id": 1,
    "amount": "87000.00",
    "type": "income",
    "category": "salary",
    "date": "2024-04-01",
    "notes": "April salary - bonus included",
    "created_by": {
      "id": 1,
      "full_name": "Admin User"
    },
    "updated_by": {
      "id": 2,
      "full_name": "Analyst User"
    },
    "updated_at": "2024-04-06T10:00:00Z"
  }
}
```

#### DELETE /api/v1/records/{id}/
Soft delete a financial record. Admin only.

**Response (204 No Content)**

#### GET /api/v1/records/deleted/
List soft-deleted records. Admin only.

**Response (200 OK):**
```json
{
  "count": 2,
  "results": [
    {
      "id": 5,
      "amount": "5000.00",
      "type": "expense",
      "category": "entertainment",
      "date": "2024-03-15",
      "deleted_at": "2024-04-06T10:30:00Z",
      "deleted_by": {
        "id": 1,
        "full_name": "Admin User"
      }
    }
  ]
}
```

#### POST /api/v1/records/{id}/restore/
Restore a soft-deleted record. Admin only.

**Response (200 OK):**
```json
{
  "message": "Record restored successfully.",
  "record": {
    "id": 5,
    "amount": "5000.00",
    "type": "expense",
    "category": "entertainment",
    "date": "2024-03-15"
  }
}
```

### Dashboard & Analytics

#### GET /api/v1/dashboard/summary/
Overall financial summary across all records. All authenticated users.

**Response (200 OK):**
```json
{
  "total_income": "425000.00",
  "total_expense": "108500.00",
  "net_balance": "316500.00",
  "savings_rate": "74.47",
  "average_income": "21250.00",
  "average_expense": "5425.00",
  "largest_income": "85000.00",
  "smallest_income": "1500.00",
  "largest_expense": "15000.00",
  "smallest_expense": "250.00",
  "transaction_count": 20
}
```

#### GET /api/v1/dashboard/summary/period/
Financial summary for a specific time period. All authenticated users.

**Query Parameters:**
| Param | Valid Values |
|-------|--------------|
| period | today, week, month, quarter, year |

**Example:** `?period=month`

**Response (200 OK):**
```json
{
  "period": "month",
  "start_date": "2024-04-01",
  "end_date": "2024-04-30",
  "total_income": "95000.00",
  "total_expense": "18500.00",
  "net_balance": "76500.00",
  "savings_rate": "80.53",
  "transaction_count": 8
}
```

#### GET /api/v1/dashboard/categories/
Category-wise breakdown of income and expenses. All authenticated users.

**Response (200 OK):**
```json
{
  "income_categories": [
    {
      "category": "salary",
      "total": "250000.00",
      "percentage": "58.82",
      "count": 8,
      "avg": "31250.00",
      "highest": "85000.00",
      "lowest": "25000.00"
    }
  ],
  "expense_categories": [
    {
      "category": "rent",
      "total": "45000.00",
      "percentage": "41.44",
      "count": 3,
      "avg": "15000.00",
      "highest": "15000.00",
      "lowest": "15000.00"
    }
  ]
}
```

**Note:** Viewers receive simplified responses without `avg`, `highest`, and `lowest` fields.

#### GET /api/v1/dashboard/trends/monthly/
Monthly income and expense trends. Analyst and Admin only.

**Query Parameters:**
| Param | Default | Range |
|-------|---------|-------|
| months | 12 | 1-60 |

**Example:** `?months=6`

**Response (200 OK):**
```json
{
  "months": 6,
  "trends": [
    {
      "month": "2024-10",
      "income": "75000.00",
      "expense": "18500.00",
      "net": "56500.00"
    },
    {
      "month": "2024-11",
      "income": "85000.00",
      "expense": "15000.00",
      "net": "70000.00"
    }
  ]
}
```

#### GET /api/v1/dashboard/trends/weekly/
Weekly income and expense trends. Analyst and Admin only.

**Query Parameters:**
| Param | Default | Range |
|-------|---------|-------|
| weeks | 12 | 1-52 |

#### GET /api/v1/dashboard/trends/daily/
Daily income and expense trends.

**Query Parameters:**
| Param | Default |
|-------|---------|
| days | 30 |

#### GET /api/v1/dashboard/trends/yearly/
Yearly comparison across multiple years.

**Response (200 OK):**
```json
{
  "years": [
    {
      "year": 2024,
      "income": "425000.00",
      "expense": "108500.00",
      "net": "316500.00"
    }
  ]
}
```

#### GET /api/v1/dashboard/recent/
Most recent financial records. All authenticated users.

**Query Parameters:**
| Param | Default | Max |
|-------|---------|-----|
| limit | 10 | 50 |

**Example:** `?limit=5`

**Response (200 OK):**
```json
{
  "recent": [
    {
      "id": 20,
      "amount": "2500.00",
      "type": "expense",
      "category": "food",
      "date": "2024-04-06",
      "created_at": "2024-04-06T14:00:00Z"
    }
  ]
}
```

#### GET /api/v1/dashboard/top/
Top income and expense records. All authenticated users.

**Query Parameters:**
| Param | Default | Max |
|-------|---------|-----|
| limit | 5 | 20 |

**Response (200 OK):**
```json
{
  "top_income": [
    {
      "id": 1,
      "amount": "85000.00",
      "category": "salary",
      "date": "2024-04-01"
    }
  ],
  "top_expense": [
    {
      "id": 3,
      "amount": "15000.00",
      "category": "rent",
      "date": "2024-04-01"
    }
  ]
}
```

#### GET /api/v1/dashboard/cash-flow/
Cash flow analysis for a specified period.

**Query Parameters:**
| Param | Default |
|-------|---------|
| period_days | 30 |
| bucket_size | daily / weekly / monthly |

**Response (200 OK):**
```json
{
  "period_days": 30,
  "buckets": [
    {
      "bucket": "2024-04-01",
      "opening_balance": "100000.00",
      "inflows": "85000.00",
      "outflows": "5000.00",
      "closing_balance": "180000.00"
    }
  ]
}
```

## Valid Categories & Types

### Transaction Types
- `income` — Money received
- `expense` — Money spent

### Categories
- **Income:** `salary`, `freelance`, `investment`
- **Expense:** `rent`, `utilities`, `food`, `transport`, `healthcare`, `entertainment`, `education`, `tax`, `other`

## Error Handling

All errors follow a consistent JSON format:

**Generic Error (4xx/5xx):**
```json
{
  "error": "Detailed description of what went wrong"
}
```

**Validation Error (400):**
```json
{
  "errors": {
    "amount": ["Amount must be a positive number"],
    "date": ["This field is required"]
  }
}
```

### Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 201 | Created |
| 204 | No Content (successful delete) |
| 400 | Bad Request / Validation Error |
| 401 | Unauthorized (missing/invalid token) |
| 403 | Forbidden (insufficient permissions) |
| 404 | Not Found |
| 405 | Method Not Allowed |
| 500 | Internal Server Error |

## Design & Architecture

### Soft Deletes

Financial records implement soft deletion via the `is_deleted` flag:
- Deleted records are excluded from all queries by default
- Use `/api/v1/records/deleted/` to view soft-deleted records (admin only)
- Records can be restored via `/api/v1/records/{id}/restore/`
- Maintains audit trail with `deleted_at` and `deleted_by` fields

### Role-Based Access Control (RBAC)

Permissions are enforced via custom decorators in `core/permissions.py`:
- `@login_required` — Returns 401 if not authenticated
- `IsAnalystOrAdmin` — Returns 403 if role not in allowed list
- `IsAdmin` — Returns 403 if not admin

Applied directly on view methods for explicit, auditable access control.

### Service Layer

Business logic is abstracted into service classes:
- `FinancialRecordService` — Transaction queries and soft delete logic
- `DashboardService` — Analytics and aggregation calculations
- Promotes code reuse and testability

### Filtering & Search

Implemented via `django-filter` with:
- Date range filtering (`start_date`, `end_date`)
- Category and type filtering
- Full-text search on notes
- Field-specific ordering
- Pagination support

### Serializers

Nested serializers provide appropriate levels of detail:
- **List** — Minimal fields (id, amount, type, category, date)
- **Detail** — Full fields including creator, timestamps, update info
- **Create/Update** — Input validation and nested writes

## Development & Testing

Run the test suite:

```bash
python manage.py test
```

Run tests for a specific app:

```bash
python manage.py test apps.records --verbosity=2
```

Generate database migrations:

```bash
python manage.py makemigrations apps.records
python manage.py migrate
```

Access Django admin:

```
http://localhost:8000/admin
```

## Deployment

### Production Checklist

- [ ] Set `DEBUG = False` in `config/settings/production.py`
- [ ] Configure `ALLOWED_HOSTS` with your domain
- [ ] Use MySQL database instead of SQLite
- [ ] Generate strong `SECRET_KEY`
- [ ] Enable HTTPS (set `SECURE_SSL_REDIRECT = True`)
- [ ] Configure static files with WhiteNoise
- [ ] Set up `.env` file with production credentials
- [ ] Use Gunicorn as WSGI server:
  ```bash
  gunicorn config.wsgi --bind 0.0.0.0:8000 --workers 4
  ```

## Environment Variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (for production)
DB_ENGINE=django.db.backends.mysql
DB_NAME=finance_db
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=3306

# JWT Settings
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_LIFETIME=60  # minutes
JWT_REFRESH_TOKEN_LIFETIME=7  # days
```


## Support & Documentation

For detailed Django documentation, visit [Django Docs](https://docs.djangoproject.com)

For DRF documentation, visit [Django REST Framework](https://www.django-rest-framework.org)

---

**Last Updated:** April 2024
