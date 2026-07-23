# MedAI Enterprise — API Reference

## Base URL

```
http://localhost:8000/api/v1
```

Interactive docs available at:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

---

## Authentication

All protected endpoints require a Bearer token in the `Authorization` header:

```
Authorization: Bearer <access_token>
```

Tokens are obtained via the `/auth/login` endpoint.

---

## Endpoints

### 🔐 Authentication

| Method | Path               | Description             | Auth Required |
|--------|--------------------|-------------------------|---------------|
| POST   | `/auth/register`   | Register a new user     | ❌            |
| POST   | `/auth/login`      | Login and get tokens    | ❌            |
| POST   | `/auth/logout`     | Invalidate token        | ✅            |
| POST   | `/auth/refresh`    | Refresh access token    | ✅            |

#### `POST /auth/login`

**Request Body:**
```json
{
  "email": "doctor@medai.com",
  "password": "securepassword"
}
```

**Response `200 OK`:**
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer"
}
```

---

### 👤 Patients

| Method | Path                  | Description               | Auth Required |
|--------|-----------------------|---------------------------|---------------|
| GET    | `/patients/`          | List all patients         | ✅            |
| POST   | `/patients/`          | Create a new patient      | ✅            |
| GET    | `/patients/{id}`      | Get a patient by ID       | ✅            |
| PUT    | `/patients/{id}`      | Update patient details    | ✅            |
| DELETE | `/patients/{id}`      | Delete a patient          | ✅ (admin)    |

#### `POST /patients/`

**Request Body:**
```json
{
  "first_name": "Jane",
  "last_name": "Doe",
  "date_of_birth": "1990-05-15",
  "gender": "female",
  "phone": "+1-555-0100",
  "blood_type": "A+"
}
```

**Response `201 Created`:**
```json
{
  "id": 1,
  "first_name": "Jane",
  "last_name": "Doe",
  "created_at": "2026-07-21T10:00:00Z"
}
```

---

### 📋 Medical Records

| Method | Path               | Description               | Auth Required |
|--------|--------------------|---------------------------|---------------|
| GET    | `/records/`        | List all records          | ✅            |
| POST   | `/records/`        | Create a medical record   | ✅            |
| GET    | `/records/{id}`    | Get a record by ID        | ✅            |
| PUT    | `/records/{id}`    | Update a record           | ✅            |
| DELETE | `/records/{id}`    | Delete a record           | ✅ (admin)    |

---

## Error Responses

| Status | Meaning                        |
|--------|-------------------------------|
| `400`  | Bad Request — validation error |
| `401`  | Unauthorized — invalid/missing token |
| `403`  | Forbidden — insufficient role  |
| `404`  | Not Found                      |
| `422`  | Unprocessable Entity           |
| `500`  | Internal Server Error          |

**Error Response Format:**
```json
{
  "detail": "Patient not found"
}
```

---

## Health Check

| Method | Path      | Description         |
|--------|-----------|---------------------|
| GET    | `/`       | Root status check   |
| GET    | `/health` | Full health check   |

---

## Rate Limiting *(planned)*

- `100 requests/minute` per IP for unauthenticated routes
- `500 requests/minute` per user for authenticated routes
