# Sprint 6 — Frontend Dashboard, Admin Panel & Docker/Build Fixes

**Date**: 2025-01-20  
**Status**: COMPLETED

---

## Build & Verification

- **TypeScript**: `npx tsc --noEmit -p tsconfig.app.json` — 0 errors in project code (only pre-existing unused `waitFor` in SearchForm.test.tsx)
- **Frontend tests**: 18 test files, 104 tests — all PASS
- **Vite build**: `npm run build` compiles successfully
- Docker configs updated for reliable `docker compose up --build`

---

## Summary of Changes

### 1. Docker / Build Fixes (4 files)

| File                  | Change                                                                                      |
| --------------------- | ------------------------------------------------------------------------------------------- |
| `frontend/Dockerfile` | Conditional `npm ci` / `npm install` based on lockfile presence                             |
| `backend/Dockerfile`  | Simplified apt-get RUN; `--reload` flag on CMD                                              |
| `docker-compose.yml`  | Backend command runs `alembic upgrade head` before uvicorn; healthcheck `start_period: 15s` |
| `Makefile`            | Added targets: `verify`, `test-all`, `test-backend`, `test-frontend`, `ci`                  |

### 2. Frontend Types & API Layer (4 files)

| File                  | Description                                                                                                                                                                                         |
| --------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `types/index.ts`      | Added `DiplomaCreateRequest`, `DiplomaUpdateRequest`, `DiplomaVersion`, `UniversityCreateRequest`, `UniversityUpdateRequest`, `CreateUserRequest`, `AuditLogEntry`, `AdminStats`, `UniversityStats` |
| `api/diplomas.ts`     | CRUD + revoke, history, QR code endpoints                                                                                                                                                           |
| `api/universities.ts` | CRUD + activate/deactivate                                                                                                                                                                          |
| `api/users.ts`        | List users, create user                                                                                                                                                                             |

### 3. State Management (2 files)

| File                    | Description                                                     |
| ----------------------- | --------------------------------------------------------------- |
| `store/diploma.ts`      | Zustand store: diplomas list, pagination, CRUD actions, filters |
| `store/notification.ts` | Toast notification store with auto-dismiss                      |

### 4. Hooks (2 files)

| File                     | Description             |
| ------------------------ | ----------------------- |
| `hooks/useDebounce.ts`   | Generic debounce hook   |
| `hooks/usePagination.ts` | Pagination state helper |

### 5. UI Components (8 files)

| Component       | Location                                                     |
| --------------- | ------------------------------------------------------------ |
| `Table<T>`      | `components/ui/Table.tsx` — Generic table with typed columns |
| `Pagination`    | `components/ui/Pagination.tsx` — Page numbers with ellipsis  |
| `StatusBadge`   | `components/ui/StatusBadge.tsx` — Diploma status mapping     |
| `Toast`         | `components/ui/Toast.tsx` — Fixed bottom-right toasts        |
| `EmptyState`    | `components/ui/EmptyState.tsx` — Icon + message + action     |
| `ConfirmDialog` | `components/ui/ConfirmDialog.tsx` — Modal w/ danger variant  |
| `Tabs`          | `components/ui/Tabs.tsx` — Horizontal tabs                   |
| `SearchInput`   | `components/ui/SearchInput.tsx` — Debounced search           |

### 6. Dashboard Layout (4 files)

| Component         | Description                                            |
| ----------------- | ------------------------------------------------------ |
| `DashboardLayout` | Sidebar + header + Outlet + Toast; mobile overlay      |
| `Sidebar`         | NavLink nav, role-conditional items, user info, logout |
| `DashboardHeader` | Page title from route, mobile menu toggle              |
| `StatsCard`       | Colored icon, big value, optional trend                |

### 7. Diploma Components (6 files)

| Component        | Description                                            |
| ---------------- | ------------------------------------------------------ |
| `DiplomaTable`   | 6-column table, row click navigate                     |
| `DiplomaFilters` | Search + status select + create button (role-gated)    |
| `DiplomaForm`    | 3-section form with validation                         |
| `DiplomaDetail`  | Status + actions, 2-column info grid, history timeline |
| `RevokeDialog`   | Modal with reason textarea (min 10 chars)              |
| `QRDisplay`      | QR image via api.qrserver.com, copy + download buttons |

### 8. University & User Components (4 files)

| Component        | Description                                             |
| ---------------- | ------------------------------------------------------- |
| `UniversityCard` | Info card with optional edit/toggle actions             |
| `UniversityForm` | Name, code, region select (14 regions), wallet address  |
| `UserTable`      | 5-column table: name, email, role, uni, status          |
| `UserForm`       | Role dropdown (scoped), university select for uni roles |

### 9. Dashboard Pages (8 files)

| Page                | Route                        | Description                             |
| ------------------- | ---------------------------- | --------------------------------------- |
| `DashboardPage`     | `/dashboard`                 | 4 stats cards + recent diplomas         |
| `DiplomasPage`      | `/dashboard/diplomas`        | Filters + table + pagination            |
| `DiplomaCreatePage` | `/dashboard/diplomas/create` | Form with toast on success              |
| `DiplomaDetailPage` | `/dashboard/diplomas/:id`    | Detail + QR + history + revoke          |
| `UniversityPage`    | `/dashboard/university`      | Own uni profile (UNIVERSITY_ADMIN)      |
| `UniversitiesPage`  | `/dashboard/universities`    | All universities (MINISTRY/SUPER_ADMIN) |
| `UsersPage`         | `/dashboard/users`           | User table + create in modal            |
| `AuditLogPage`      | `/dashboard/audit-log`       | Paginated audit logs (admin only)       |

### 10. Auth & Routing (2 files)

| File                                 | Description                                                        |
| ------------------------------------ | ------------------------------------------------------------------ |
| `components/auth/ProtectedRoute.tsx` | Auth check, role gating, redirect to `/login`                      |
| `App.tsx`                            | Lazy-loaded dashboard routes with Suspense, ProtectedRoute wrapper |

### 11. CSS (1 file)

| File        | Change                                                                  |
| ----------- | ----------------------------------------------------------------------- |
| `index.css` | Added `@keyframes slide-in-right` + `.animate-slide-in-right` for toast |

### 12. Backend Additions (3 files)

| File                     | Description                                                    |
| ------------------------ | -------------------------------------------------------------- |
| `api/v1/routes/admin.py` | `GET /admin/audit-logs` — paginated, SUPER_ADMIN/MINISTRY only |
| `api/v1/routes/auth.py`  | `GET /auth/users` — list users scoped by role                  |
| `api/v1/router.py`       | Registered admin router at `/admin` prefix                     |

---

## Route Map

| Route                        | Page              | Roles                                   |
| ---------------------------- | ----------------- | --------------------------------------- |
| `/`                          | HomePage          | Public                                  |
| `/verify`                    | VerifyPage        | Public                                  |
| `/login`                     | LoginPage         | Public                                  |
| `/dashboard`                 | DashboardPage     | All authenticated                       |
| `/dashboard/diplomas`        | DiplomasPage      | All authenticated                       |
| `/dashboard/diplomas/create` | DiplomaCreatePage | All authenticated                       |
| `/dashboard/diplomas/:id`    | DiplomaDetailPage | All authenticated                       |
| `/dashboard/university`      | UniversityPage    | UNIVERSITY_ADMIN, UNIVERSITY_OPERATOR   |
| `/dashboard/universities`    | UniversitiesPage  | SUPER_ADMIN, MINISTRY                   |
| `/dashboard/users`           | UsersPage         | SUPER_ADMIN, MINISTRY, UNIVERSITY_ADMIN |
| `/dashboard/audit-log`       | AuditLogPage      | SUPER_ADMIN, MINISTRY                   |

---

## Role-Based Access Matrix

| Feature             | SUPER_ADMIN |     MINISTRY     |  UNIVERSITY_ADMIN   | UNIVERSITY_OPERATOR |
| ------------------- | :---------: | :--------------: | :-----------------: | :-----------------: |
| Dashboard stats     | Admin stats |   Admin stats    |      Uni stats      |      Uni stats      |
| View diplomas       |     All     |       All        |       Own uni       |       Own uni       |
| Create diplomas     |     Yes     |       Yes        |         Yes         |         Yes         |
| Revoke diplomas     |     Yes     |       Yes        |         Yes         |         No          |
| Manage universities |     All     |       All        |      Own only       |      View only      |
| Manage users        |  All roles  | UNIVERSITY_ADMIN | UNIVERSITY_OPERATOR |          —          |
| Audit logs          |     Yes     |       Yes        |          —          |          —          |

---

## Test Summary

| Test File                   |  Tests  |    Status    |
| --------------------------- | :-----: | :----------: |
| App.test.tsx                |    4    |     PASS     |
| Header.test.tsx             |    5    |     PASS     |
| LoginForm.test.tsx          |    6    |     PASS     |
| SearchForm.test.tsx         |    5    |     PASS     |
| VerificationResult.test.tsx |    5    |     PASS     |
| DiplomaTable.test.tsx       |    6    |     PASS     |
| DiplomaForm.test.tsx        |    7    |     PASS     |
| Sidebar.test.tsx            |    6    |     PASS     |
| Pagination.test.tsx         |    8    |     PASS     |
| HomePage.test.tsx           |    5    |     PASS     |
| LoginPage.test.tsx          |    5    |     PASS     |
| VerifyPage.test.tsx         |    6    |     PASS     |
| DashboardPage.test.tsx      |    4    |     PASS     |
| DiplomasPage.test.tsx       |    4    |     PASS     |
| DiplomaCreatePage.test.tsx  |    4    |     PASS     |
| auth.test.ts                |    6    |     PASS     |
| verification.test.ts        |    6    |     PASS     |
| diploma.test.ts             |   10    |     PASS     |
| **Total**                   | **104** | **ALL PASS** |

---

## New File Inventory (42 files)

### Frontend (39 new + 3 modified)

**New files:**

- `src/api/diplomas.ts`, `src/api/universities.ts`, `src/api/users.ts`
- `src/store/diploma.ts`, `src/store/notification.ts`
- `src/hooks/useDebounce.ts`, `src/hooks/usePagination.ts`
- `src/components/ui/Table.tsx`, `Pagination.tsx`, `StatusBadge.tsx`, `Toast.tsx`, `EmptyState.tsx`, `ConfirmDialog.tsx`, `Tabs.tsx`, `SearchInput.tsx`
- `src/components/dashboard/DashboardLayout.tsx`, `Sidebar.tsx`, `DashboardHeader.tsx`, `StatsCard.tsx`
- `src/components/diplomas/DiplomaTable.tsx`, `DiplomaFilters.tsx`, `DiplomaForm.tsx`, `DiplomaDetail.tsx`, `RevokeDialog.tsx`, `QRDisplay.tsx`
- `src/components/universities/UniversityCard.tsx`, `UniversityForm.tsx`
- `src/components/users/UserTable.tsx`, `UserForm.tsx`
- `src/components/auth/ProtectedRoute.tsx`
- `src/pages/dashboard/DashboardPage.tsx`, `DiplomasPage.tsx`, `DiplomaCreatePage.tsx`, `DiplomaDetailPage.tsx`, `UniversityPage.tsx`, `UniversitiesPage.tsx`, `UsersPage.tsx`, `AuditLogPage.tsx`

**Modified files:**

- `src/types/index.ts` (added 10 interfaces)
- `src/App.tsx` (added lazy dashboard routes)
- `src/index.css` (added slide-in animation)

### Backend (3 new/modified)

- `app/api/v1/routes/admin.py` (NEW)
- `app/api/v1/routes/auth.py` (added GET /users)
- `app/api/v1/router.py` (registered admin router)

### Tests (7 new)

- `__tests__/components/DiplomaTable.test.tsx`
- `__tests__/components/DiplomaForm.test.tsx`
- `__tests__/components/Sidebar.test.tsx`
- `__tests__/components/Pagination.test.tsx`
- `__tests__/pages/DashboardPage.test.tsx`
- `__tests__/pages/DiplomasPage.test.tsx`
- `__tests__/pages/DiplomaCreatePage.test.tsx`
- `__tests__/store/diploma.test.ts`

---

## Known Limitations

1. **No edit diploma page** — only create and view; edit via version system is Sprint 7
2. **QR code uses external service** (api.qrserver.com) — needs fallback or local generation
3. **Stats API endpoints** must exist on backend (`/stats/admin`, `/stats/university/:id`) — currently shown with zeroes if not available
4. **Audit log** shows simplified data; no filtering/search yet
5. **University form** does not validate wallet address format (0x... hex)

---

## Sprint 7 Preview

- Diploma edit/versioning workflow
- Advanced search and filtering with URL persistence
- Export (PDF, CSV, Excel)
- Real-time notifications via WebSocket
- E2E tests with Playwright
- Performance optimization (React.memo, virtual scrolling)
- IPFS integration for diploma document storage
