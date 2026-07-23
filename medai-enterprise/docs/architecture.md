# MedAI Enterprise — Architecture

## Overview

MedAI Enterprise is a full-stack AI-powered medical platform designed for healthcare organizations. It follows a clean, layered architecture separating concerns across the frontend, backend API, AI/ML inference, and data storage layers.

---

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                        Clients                          │
│          Web App (React/Next.js) · Mobile App           │
└────────────────────┬────────────────────────────────────┘
                     │ HTTPS / REST / WebSocket
┌────────────────────▼────────────────────────────────────┐
│                  FastAPI Backend                         │
│   ┌──────────┐  ┌───────────┐  ┌──────────────────┐    │
│   │   Auth   │  │  Patients │  │  Medical Records  │    │
│   └──────────┘  └───────────┘  └──────────────────┘    │
│   ┌──────────────────────────────────────────────────┐  │
│   │            Services / Business Logic              │  │
│   └──────────────────────────────────────────────────┘  │
│   ┌──────────────────────────────────────────────────┐  │
│   │         SQLAlchemy ORM (Async)                    │  │
│   └──────────────────────────────────────────────────┘  │
└──────────────┬──────────────────────┬───────────────────┘
               │                      │
┌──────────────▼──────┐  ┌────────────▼────────────────┐
│   PostgreSQL DB      │  │     AI/ML Model Service      │
│   (Primary Store)    │  │  (Python inference engine)   │
└─────────────────────┘  └─────────────────────────────┘
```

---

## Layer Breakdown

### 1. API Layer (`app/api/`)
- Versioned REST endpoints (`/api/v1/`)
- Request validation via Pydantic schemas
- JWT-based authentication middleware

### 2. Core Layer (`app/core/`)
- `config.py` — Centralized settings via `pydantic-settings`
- `security.py` — Password hashing (bcrypt), JWT creation/verification
- `logging.py` — Structured logging

### 3. Database Layer (`app/database/`)
- Async SQLAlchemy with PostgreSQL via `asyncpg`
- Declarative Base with shared `id`, `created_at`, `updated_at` columns
- Session management with dependency injection

### 4. Models Layer (`app/models/`)
- SQLAlchemy ORM models representing database tables
- Relationships defined using `relationship()`

### 5. Schemas Layer (`app/schemas/`)
- Pydantic models for request/response serialization
- Separate `Create`, `Update`, `Read` schemas per entity

### 6. Services Layer (`app/services/`)
- Business logic decoupled from HTTP layer
- Reusable across different endpoints

### 7. Utils Layer (`app/utils/`)
- Shared utility functions (date helpers, formatters, validators)

---

## Technology Stack

| Layer        | Technology                         |
|-------------|-------------------------------------|
| API          | FastAPI 0.110+                     |
| ORM          | SQLAlchemy 2.0 (async)             |
| Database     | PostgreSQL 15+                     |
| Auth         | JWT (python-jose) + bcrypt         |
| Validation   | Pydantic v2                        |
| Migrations   | Alembic                            |
| AI/ML        | PyTorch / scikit-learn             |
| Deployment   | Docker + Docker Compose            |

---

## Security Design

- Passwords hashed with **bcrypt**
- Short-lived **JWT access tokens** (30 min) + **refresh tokens** (7 days)
- Role-Based Access Control (RBAC): `admin`, `doctor`, `nurse`, `patient`
- All endpoints protected via OAuth2 bearer scheme

---

## Deployment

```
docker-compose up --build
```

Services:
- `api` — FastAPI app on port `8000`
- `db` — PostgreSQL on port `5432`
- `nginx` — Reverse proxy on port `80/443`
