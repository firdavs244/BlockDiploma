# Sprint 4 — Authentication, API Endpoints & Security ✅

**Sprint dates**: June 2025  
**Status**: COMPLETED

---

## Summary

Sprint 4 delivers the full REST API layer for BlockDiploma: JWT-based authentication (access + refresh tokens), role-based authorization, all CRUD endpoints for diplomas, universities, verification, statistics, Redis-based rate limiting for public endpoints, and audit logging middleware. The API is fully documented via Swagger UI at `/docs`.

---

## What Was Built

### 1. Authentication System

- **JWT tokens** (HS256) via `python-jose` / `passlib[bcrypt]`
  - Access tokens: configurable expiry (`ACCESS_TOKEN_EXPIRE_MINUTES`, default 30 min)
  - Refresh tokens: configurable expiry (`REFRESH_TOKEN_EXPIRE_DAYS`, default 7 days)
- **Login** (`POST /api/v1/auth/login`): email + password → token pair
- **Refresh** (`POST /api/v1/auth/refresh`): refresh token → new token pair
- **Profile** (`GET /api/v1/auth/me`): current user + university name
- **User creation** (`POST /api/v1/auth/users`): role-hierarchy enforcement

### 2. Role-Based Access Control (RBAC)

| Role                | Can Create Users               | Diploma Access               | University Mgmt          |
| ------------------- | ------------------------------ | ---------------------------- | ------------------------ |
| SUPER_ADMIN         | Any role                       | All universities             | Full CRUD + (de)activate |
| MINISTRY            | UNIVERSITY_ADMIN, UNI_OPERATOR | All universities             | Full CRUD + (de)activate |
| UNIVERSITY_ADMIN    | UNIVERSITY_OPERATOR (own uni)  | Own university only          | Update own only          |
| UNIVERSITY_OPERATOR | —                              | Own university (create only) | Read only                |

### 3. API Endpoints

#### Authentication (`/api/v1/auth`)

| Method | Path     | Auth | Description               |
| ------ | -------- | ---- | ------------------------- |
| POST   | /login   | No   | Login with email/password |
| POST   | /refresh | No   | Refresh access token      |
| GET    | /me      | Yes  | Get current user profile  |
| POST   | /users   | Yes  | Create new user (admin+)  |

#### Universities (`/api/v1/universities`)

| Method | Path             | Auth | Min Role       |
| ------ | ---------------- | ---- | -------------- |
| GET    | /                | No   | Public         |
| POST   | /                | Yes  | MINISTRY+      |
| GET    | /{id}            | No   | Public         |
| PATCH  | /{id}            | Yes  | UNI_ADMIN+ own |
| POST   | /{id}/deactivate | Yes  | MINISTRY+      |
| POST   | /{id}/reactivate | Yes  | MINISTRY+      |

#### Diplomas (`/api/v1/diplomas`)

| Method | Path          | Auth | Min Role            |
| ------ | ------------- | ---- | ------------------- |
| GET    | /             | Yes  | Any authenticated   |
| POST   | /             | Yes  | UNI_ADMIN/OPERATOR  |
| GET    | /{id}         | Yes  | Own uni or admin    |
| PATCH  | /{id}         | Yes  | UNI_ADMIN/OPERATOR  |
| POST   | /{id}/revoke  | Yes  | UNI_ADMIN+ (not op) |
| GET    | /{id}/history | Yes  | Own uni or admin    |
| GET    | /{id}/qr      | Yes  | Own uni or admin    |

#### Verification (`/api/v1/verify`)

| Method | Path       | Auth | Description               |
| ------ | ---------- | ---- | ------------------------- |
| POST   | /by-number | No   | Verify by number + code   |
| POST   | /by-hash   | No   | Verify by blockchain hash |
| GET    | /{hash}    | No   | QR code URL verification  |

#### Statistics (`/api/v1/stats`)

| Method | Path             | Auth | Min Role     |
| ------ | ---------------- | ---- | ------------ |
| GET    | /public          | No   | Public       |
| GET    | /admin           | Yes  | MINISTRY+    |
| GET    | /university/{id} | Yes  | Own or admin |

### 4. Middleware

- **AuditMiddleware**: logs every `/api/` request (method, path, status, duration, IP, user-agent) to `audit_logs` table
- **RateLimitMiddleware**: Redis sliding window
  - Login: 10 requests/minute
  - Verify: 30 requests/minute
  - General: 100 requests/minute
  - Fail-open if Redis unavailable

### 5. Database Seeding

- Auto-seeds in `development` environment on startup
- Creates 1 university (BUXDU) + 4 users:
  - `admin@blockdiploma.uz` / `Admin123!@#` (SUPER_ADMIN)
  - `ministry@blockdiploma.uz` / `Ministry123!@#` (MINISTRY)
  - `admin@buxdu.uz` / `BuxDU123!@#` (UNIVERSITY_ADMIN)
  - `operator@buxdu.uz` / `Operator123!@#` (UNIVERSITY_OPERATOR)

---

## Files Created / Modified

### New Files

| File                                        | Purpose                                                   |
| ------------------------------------------- | --------------------------------------------------------- |
| `app/core/constants.py`                     | Audit actions, entity types, user roles, diploma statuses |
| `app/middleware/__init__.py`                | Middleware package                                        |
| `app/middleware/audit.py`                   | Audit logging middleware                                  |
| `app/middleware/rate_limit.py`              | Redis rate limiting middleware                            |
| `app/schemas/verification.py`               | Verification request/response schemas                     |
| `app/services/auth_service.py`              | Authentication business logic                             |
| `app/services/stats_service.py`             | Statistics aggregation service                            |
| `app/db/seed.py`                            | Database seeding for development                          |
| `tests/unit/services/test_auth_service.py`  | 11 unit tests for AuthService                             |
| `tests/unit/services/test_stats_service.py` | 3 unit tests for StatsService                             |
| `tests/integration/test_auth.py`            | 16 integration tests for auth endpoints                   |
| `tests/integration/test_universities.py`    | 14 integration tests for university endpoints             |
| `tests/integration/test_diplomas.py`        | 21 integration tests for diploma endpoints                |
| `tests/integration/test_verification.py`    | 10 integration tests for verification                     |
| `tests/integration/test_stats.py`           | 8 integration tests for statistics                        |

### Modified Files

| File                                | Changes                                              |
| ----------------------------------- | ---------------------------------------------------- |
| `app/core/security.py`              | Full JWT + password hashing implementation           |
| `app/schemas/auth.py`               | Added RefreshRequest, UserProfile, CreateUserRequest |
| `app/api/v1/dependencies.py`        | Auth dependencies + service factories                |
| `app/api/v1/routes/auth.py`         | Login, refresh, me, create user endpoints            |
| `app/api/v1/routes/universities.py` | Full CRUD + (de)activate with RBAC                   |
| `app/api/v1/routes/diplomas.py`     | Full CRUD + revoke, history, QR with RBAC            |
| `app/api/v1/routes/verification.py` | Public verify endpoints                              |
| `app/api/v1/routes/stats.py`        | Public + admin + university stats                    |
| `app/api/v1/routes/health.py`       | Added environment field                              |
| `app/api/v1/router.py`              | Wired all route modules                              |
| `app/main.py`                       | Middleware registration + seed call                  |
| `app/repositories/diploma_repo.py`  | Added count_by_university_and_status                 |
| `tests/conftest.py`                 | Fake blockchain/IPFS + auth fixtures                 |

---

## Test Coverage

| Suite       | File                  | Tests  |
| ----------- | --------------------- | ------ |
| Unit        | test_auth_service.py  | 11     |
| Unit        | test_stats_service.py | 3      |
| Integration | test_auth.py          | 16     |
| Integration | test_universities.py  | 14     |
| Integration | test_diplomas.py      | 21     |
| Integration | test_verification.py  | 10     |
| Integration | test_stats.py         | 8      |
| **Total**   |                       | **83** |

---

## Dependencies Added

- `python-jose[cryptography]` — JWT encoding/decoding
- `passlib[bcrypt]` — Password hashing
- `redis[hiredis]` — Rate limiting backend (optional, fail-open)

---

## Known Limitations

- Rate limiting requires Redis; fails open (no limiting) if Redis is unavailable
- Token blacklist/revocation not implemented — refresh tokens valid until expiry
- No email verification or password reset flow
- Audit middleware logs are basic (no request body capture for privacy)

---

## Sprint 5 Preview

- **Frontend Public Portal**: React + TypeScript SPA
  - Public verification page (search by number or scan QR)
  - Login page and protected dashboard
  - University and diploma management screens
  - Statistics dashboard
