# Sprint 1: Infrastructure and Foundation - Completed

## Summary

Sprint 1 established the full project infrastructure for BlockDiploma, a blockchain-based diploma verification system for Uzbekistan universities. All services are containerized with Docker Compose and can be started with a single `docker compose up --build` command.

## Files Created

### Root

- `docker-compose.yml` - 6 services: postgres, redis, blockchain, backend, frontend, nginx
- `.env.example` - Environment variable template
- `.gitignore` - Git ignore rules for Python, Node, Docker, IDEs
- `README.md` - Project overview and quick start guide
- `Makefile` - Command shortcuts (make up, make test, make down, etc.)

### Backend (`backend/`)

- `Dockerfile` - Python 3.12-slim based image
- `requirements.txt` - FastAPI, SQLAlchemy, Alembic, and all dependencies
- `pyproject.toml` - Black, Ruff, and pytest configuration
- `alembic.ini` - Alembic configuration
- `alembic/env.py` - Async Alembic environment
- `alembic/script.py.mako` - Migration template
- `alembic/versions/001_initial.py` - Initial migration (all 6 tables)
- `app/__init__.py`
- `app/main.py` - FastAPI app with lifespan, CORS, exception handlers, logging middleware
- `app/config.py` - Pydantic Settings from environment variables
- `app/db/__init__.py`
- `app/db/session.py` - Async SQLAlchemy engine and session factory
- `app/models/__init__.py`
- `app/models/base.py` - DeclarativeBase and TimestampMixin (id, created_at, updated_at)
- `app/models/university.py` - University model
- `app/models/user.py` - User model with roles
- `app/models/diploma.py` - Diploma model with blockchain fields
- `app/models/diploma_version.py` - DiplomaVersion model for audit trail
- `app/models/audit_log.py` - AuditLog model
- `app/models/verification_log.py` - VerificationLog model
- `app/schemas/__init__.py`
- `app/schemas/common.py` - SuccessResponse, ErrorResponse, PaginationParams
- `app/schemas/university.py` - University CRUD schemas
- `app/schemas/diploma.py` - Diploma CRUD schemas with diploma_number validation
- `app/schemas/user.py` - User CRUD schemas
- `app/schemas/auth.py` - Login, Token, Password schemas
- `app/core/__init__.py`
- `app/core/exceptions.py` - 7 custom exception classes
- `app/core/responses.py` - Helper functions for standardized responses
- `app/core/security.py` - Placeholder for Sprint 3
- `app/api/__init__.py`
- `app/api/v1/__init__.py`
- `app/api/v1/router.py` - Aggregates all route modules
- `app/api/v1/dependencies.py` - Shared dependencies (get_db)
- `app/api/v1/routes/__init__.py`
- `app/api/v1/routes/health.py` - GET /health and GET /ready
- `app/api/v1/routes/diplomas.py` - Placeholder for Sprint 3
- `app/api/v1/routes/universities.py` - Placeholder for Sprint 3
- `app/api/v1/routes/auth.py` - Placeholder for Sprint 3
- `app/api/v1/routes/verification.py` - Placeholder for Sprint 4
- `app/api/v1/routes/stats.py` - Placeholder for Sprint 5
- `app/services/__init__.py` - Placeholder
- `app/repositories/__init__.py` - Placeholder
- `tests/__init__.py`
- `tests/conftest.py` - Test database, fixtures, async test client
- `tests/unit/__init__.py`
- `tests/unit/test_health.py` - Health and readiness endpoint tests
- `tests/integration/__init__.py`
- `tests/integration/test_db_connection.py` - DB connection, table creation, CRUD, unique constraint tests

### Frontend (`frontend/`)

- `Dockerfile` - Node 20-alpine based image
- `package.json` - React 19, Vite 6, Tailwind, React Router v7, Zustand, Lucide
- `tsconfig.json`, `tsconfig.app.json`, `tsconfig.node.json` - TypeScript strict config
- `vite.config.ts` - Vite with API proxy and vitest config
- `tailwind.config.ts` - Custom primary (deep blue) and secondary (gold) colors
- `postcss.config.js` - PostCSS with Tailwind and Autoprefixer
- `eslint.config.js` - ESLint with React hooks, refresh, and prettier
- `index.html` - HTML entry with Inter font
- `src/main.tsx` - React entry point
- `src/App.tsx` - BrowserRouter with routes
- `src/index.css` - Tailwind imports
- `src/vite-env.d.ts` - Vite type reference
- `src/test-setup.ts` - Testing library jest-dom setup
- `src/api/client.ts` - Axios instance with interceptors and typed helpers
- `src/types/index.ts` - TypeScript interfaces for all entities
- `src/store/index.ts` - Placeholder for Zustand stores
- `src/hooks/index.ts` - Placeholder for custom hooks
- `src/utils/index.ts` - Placeholder for utilities
- `src/components/ui/Button.tsx` - 5 variants, 3 sizes, loading state
- `src/components/ui/Input.tsx` - Label, error, helper text, icons
- `src/components/ui/Card.tsx` - Card with Header, Body, Footer
- `src/components/ui/Badge.tsx` - 5 variants (success, warning, error, info, neutral)
- `src/components/ui/Spinner.tsx` - Loading spinner
- `src/components/ui/Modal.tsx` - Portal-based modal with Escape to close
- `src/components/layout/Header.tsx` - Logo, nav links, responsive mobile menu
- `src/components/layout/Footer.tsx` - Copyright and branding
- `src/components/layout/RootLayout.tsx` - Header + content + footer wrapper
- `src/pages/HomePage.tsx` - Hero, features, how-it-works, stats, CTA
- `src/pages/VerifyPage.tsx` - Search input placeholder
- `src/pages/NotFoundPage.tsx` - 404 page
- `src/__tests__/App.test.tsx` - Render, hero, navigation tests

### Contracts (`contracts/`)

- `Dockerfile` - Node 20-alpine, runs Hardhat node
- `package.json` - Hardhat, OpenZeppelin, toolbox
- `hardhat.config.ts` - Solidity 0.8.28, optimizer, network configs
- `tsconfig.json` - TypeScript config
- `contracts/.gitkeep`, `scripts/.gitkeep`, `test/.gitkeep` - Placeholder dirs

### Nginx (`nginx/`)

- `nginx.conf` - Reverse proxy: /api/ -> backend, / -> frontend

## Key Architectural Decisions

1. **Two-layer storage model**: Blockchain stores hashes/status (immutable), PostgreSQL stores personal data (mutable, private). IPFS for encrypted backup.
2. **Async everywhere**: SQLAlchemy 2.0 async mode with asyncpg driver, async Alembic migrations.
3. **UUID primary keys**: Using PostgreSQL gen_random_uuid() for all table IDs.
4. **TimestampMixin**: All models inherit id, created_at, updated_at from a shared mixin.
5. **Standardized API responses**: All endpoints return `{success, data, meta}` or `{success, error}`.
6. **Custom exception hierarchy**: BlockDiplomaException base with 7 specific exception types.
7. **Diploma number format**: `XX 0000000` (2 uppercase letters + space + 7 digits), enforced in schemas.
8. **Unique constraint**: diploma_number + university_id composite unique index — same number can exist at different universities.
9. **Tailwind custom colors**: primary (deep blue #1e3a5f) and secondary (gold #c5a54e) for institutional trust.
10. **Hot reload**: Backend and frontend volumes are mounted for development hot-reload.

## Database Schema Summary

| Table             | Description             | Key Columns                                                                           |
| ----------------- | ----------------------- | ------------------------------------------------------------------------------------- |
| universities      | Registered universities | id, name, code (unique), is_active                                                    |
| users             | System users with RBAC  | id, email (unique), role, university_id (FK)                                          |
| diplomas          | Diploma records         | id, diploma_number, student_full_name, status, university_id (FK), blockchain_tx_hash |
| diploma_versions  | Versioned snapshots     | id, diploma_id (FK), version_number, data_snapshot                                    |
| audit_logs        | System action log       | id, user_id (FK), action, entity_type, entity_id                                      |
| verification_logs | Verification attempts   | id, diploma_number, verification_method, result                                       |

## Docker Services and Ports

| Service    | Port | Image/Build                | Healthcheck              |
| ---------- | ---- | -------------------------- | ------------------------ |
| postgres   | 5432 | postgres:16-alpine         | pg_isready               |
| redis      | 6379 | redis:7-alpine             | redis-cli ping           |
| blockchain | 8545 | ./contracts (Hardhat node) | JSON-RPC eth_blockNumber |
| backend    | 8000 | ./backend (FastAPI)        | GET /api/v1/health       |
| frontend   | 5173 | ./frontend (Vite)          | -                        |
| nginx      | 80   | nginx:alpine               | -                        |

## How to Run

```bash
# Start everything
cp .env.example .env
make up

# Run migrations
make migrate

# Run backend tests
make test

# Run frontend tests
make test-front

# View logs
make logs

# Stop everything
make down
```

## Known Limitations

- **No authentication yet**: Auth routes are placeholders. JWT implementation comes in Sprint 3.
- **No smart contracts deployed**: Hardhat node runs empty. Contracts come in Sprint 2.
- **No IPFS integration**: IPFS keys are empty placeholders.
- **Frontend tests are basic**: Only render tests, no interaction/API mocking tests yet.
- **No CI/CD pipeline**: GitHub Actions setup not included in this sprint.
- **CORS is fully open**: `allow_origins=["*"]` is development-only; must be restricted for production.
- **Test database**: Integration tests require a separate `blockdiploma_test` database to be created.

## What Sprint 2 Needs to Do

1. **Smart Contract Development**: Write the DiplomaRegistry contract in Solidity with functions for registering, revoking, and verifying diplomas.
2. **Contract Testing**: Write comprehensive Hardhat tests for the smart contract.
3. **Contract Deployment Scripts**: Create deployment scripts for local Hardhat node and Polygon testnet.
4. **Backend Blockchain Integration**: Create a blockchain service in the backend that interacts with the deployed contract via ethers/web3.
5. **Update CONTRACT_ADDRESS**: After deployment, set the contract address in .env.
6. **IPFS Integration**: Set up Pinata or similar IPFS pinning service for diploma metadata.
