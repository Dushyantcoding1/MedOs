# MedAI Enterprise — Meeting Notes

> This file is a running log of team meetings. Add new entries at the **top** in reverse chronological order.

---

## Meeting Template

```
## [YYYY-MM-DD] — [Meeting Title]
**Attendees:** 
**Facilitator:** 

### Agenda
1. 

### Discussion
- 

### Decisions Made
- 

### Action Items
| Task | Owner | Due Date |
|------|-------|----------|
|      |       |          |

### Next Meeting
📅 Date: 
```

---

## 2026-07-21 — Project Kickoff

**Attendees:** Full Team  
**Facilitator:** Project Lead

### Agenda
1. Project scope and goals
2. Technology stack decisions
3. Folder structure and conventions
4. Documentation standards
5. Sprint planning

### Discussion
- Agreed on **FastAPI** for the backend due to its async support and auto-generated OpenAPI docs
- **PostgreSQL** selected as primary database with async SQLAlchemy
- Backend structured into `api/`, `core/`, `database/`, `models/`, `schemas/`, `services/`, `utils/`
- Documentation to be maintained in `docs/` as the project grows
- `.env` used for all environment-specific configuration — never committed to git

### Decisions Made
- ✅ Use FastAPI + PostgreSQL + asyncpg
- ✅ JWT for authentication (access + refresh tokens)
- ✅ RBAC with 4 roles: `admin`, `doctor`, `nurse`, `patient`
- ✅ All docs live in `docs/` and must be kept up to date
- ✅ Pydantic v2 for schema validation
- ✅ Alembic for database migrations

### Action Items

| Task                              | Owner        | Due Date   |
|-----------------------------------|--------------|------------|
| Implement JWT auth endpoints      | Backend Dev  | 2026-07-28 |
| Set up Alembic migrations         | Backend Dev  | 2026-07-28 |
| Create Pydantic schemas           | Backend Dev  | 2026-07-28 |
| Set up pytest test suite          | QA           | 2026-07-31 |
| Design database ERD diagram       | Architect     | 2026-07-25 |
| Frontend scaffolding              | Frontend Dev | 2026-07-28 |

### Next Meeting
📅 Date: 2026-07-28 — Sprint 1 Review

---

*Add future meeting notes above this line.*
