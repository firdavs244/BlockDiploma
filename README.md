# BlockDiploma

Blockchain-based diploma verification system for Uzbekistan universities.

## Overview

BlockDiploma allows universities to register diplomas on Polygon blockchain. Anyone can verify a diploma in seconds for free by scanning a QR code or entering a diploma number.

**Two-layer storage model:**

- **Blockchain (Polygon):** stores only hashes and status (public, immutable)
- **PostgreSQL:** stores detailed personal data (private, mutable)
- **IPFS:** stores encrypted diploma metadata as decentralized backup

## Quick Start

```bash
# Copy environment file
cp .env.example .env

# Start all services
make up

# Run database migrations
make migrate

# View logs
make logs
```

## Services

| Service    | Port | Description              |
| ---------- | ---- | ------------------------ |
| nginx      | 80   | Reverse proxy            |
| backend    | 8000 | FastAPI application      |
| frontend   | 5173 | React application        |
| postgres   | 5432 | PostgreSQL database      |
| redis      | 6379 | Redis cache              |
| blockchain | 8545 | Hardhat local blockchain |

## Development

```bash
# Run backend tests
make test

# Run frontend tests
make test-front

# Open backend shell
make shell

# Open database shell
make db-shell

# Stop all services
make down

# Stop and remove volumes
make clean
```

## Tech Stack

- **Backend:** Python 3.12, FastAPI, SQLAlchemy 2.0, Alembic, Pydantic V2
- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS, React Router v7
- **Blockchain:** Solidity 0.8.28, Hardhat, OpenZeppelin
- **Database:** PostgreSQL 16, Redis 7
- **Infrastructure:** Docker Compose, Nginx
