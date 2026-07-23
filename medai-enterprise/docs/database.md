# MedAI Enterprise — Database Documentation

## Overview

MedAI uses **PostgreSQL 15+** as its primary relational database, accessed asynchronously via **SQLAlchemy 2.0** with the `asyncpg` driver.

---

## Connection

Configured via `.env`:

```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/medai
```

The async engine and session factory live in `app/database/session.py`.

---

## Base Model

All tables inherit from `app/database/base.py`:

| Column       | Type        | Description                   |
|-------------|-------------|-------------------------------|
| `id`         | Integer PK  | Auto-increment primary key    |
| `created_at` | DateTime    | Row creation timestamp (UTC)  |
| `updated_at` | DateTime    | Last update timestamp (UTC)   |

---

## Tables

### `users`
Stores authentication credentials and roles.

| Column            | Type        | Notes                              |
|------------------|-------------|------------------------------------|
| `id`              | Integer PK  |                                    |
| `email`           | String(255) | Unique, indexed                    |
| `hashed_password` | String(255) | bcrypt hash                        |
| `full_name`       | String(255) | Optional                           |
| `role`            | Enum        | `admin`, `doctor`, `nurse`, `patient` |
| `is_active`       | Boolean     | Default: `true`                    |
| `is_verified`     | Boolean     | Email verification status          |
| `created_at`      | DateTime    |                                    |
| `updated_at`      | DateTime    |                                    |

---

### `patients`
Medical demographic information linked to a user account.

| Column              | Type        | Notes                    |
|--------------------|-------------|--------------------------|
| `id`                | Integer PK  |                          |
| `user_id`           | FK → users  | Optional link            |
| `first_name`        | String(100) |                          |
| `last_name`         | String(100) |                          |
| `date_of_birth`     | Date        |                          |
| `gender`            | Enum        | `male`, `female`, `other`|
| `phone`             | String(20)  |                          |
| `address`           | Text        |                          |
| `blood_type`        | String(5)   | e.g. `A+`, `O-`          |
| `emergency_contact` | String(255) |                          |
| `created_at`        | DateTime    |                          |
| `updated_at`        | DateTime    |                          |

---

### `medical_records` *(planned)*
Clinical records, diagnoses, prescriptions, and lab results.

| Column        | Type        | Notes                       |
|--------------|-------------|-----------------------------|
| `id`          | Integer PK  |                             |
| `patient_id`  | FK → patients |                           |
| `doctor_id`   | FK → users  |                             |
| `record_type` | Enum        | `diagnosis`, `prescription`, `lab` |
| `notes`       | Text        | Clinical notes              |
| `attachments` | JSONB       | File paths / URLs           |
| `created_at`  | DateTime    |                             |
| `updated_at`  | DateTime    |                             |

---

## Migrations

Managed via **Alembic**.

```bash
# Initialize (first time only)
alembic init alembic

# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback one step
alembic downgrade -1
```

---

## Entity Relationship Diagram

```
users ──────────────── patients
  │                       │
  │ (doctor_id)           │ (patient_id)
  └──────────── medical_records
```

---

## Backup & Recovery

```bash
# Backup
pg_dump -U user medai > backup_$(date +%Y%m%d).sql

# Restore
psql -U user medai < backup_20260101.sql
```
