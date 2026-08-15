# Sprint 3: Backend Core Services — Completed

## Summary

Sprint 3 implemented the backend core services layer connecting FastAPI to the blockchain and IPFS. This includes: enhanced repositories with search/stats methods, a split blockchain service (client + ops), IPFS service (mock + Pinata stub), keccak256 hash service matching Solidity, diploma and university business services, and FastAPI dependency injection wiring. All **181 tests pass** (61 repository + 120 service).

## Architecture Overview

```
FastAPI Routes
    │
    ▼
dependencies.py  (DI wiring)
    │
    ├─► DiplomaService        ──► DiplomaRepo, UniversityRepo, AuditLogRepo
    │       │                       VerificationLogRepo
    │       ├─► DiplomaBlockchainOps ──► BlockchainClient ──► Web3 (HTTPProvider)
    │       └─► BaseIPFSClient       ──► MockIPFSClient / PinataIPFSClient
    │
    └─► UniversityService     ──► UniversityRepo, AuditLogRepo
            └─► UniversityBlockchainOps ──► BlockchainClient
```

All blockchain calls use `asyncio.to_thread()` to avoid blocking the event loop since web3.py is synchronous. Services receive repositories and ops objects via constructor injection.

## Repository Layer

### Base Repository (`app/repositories/base.py` — 49 lines)

Generic CRUD base: `BaseRepository(Generic[ModelType])` provides `get_by_id`, `get_all(skip, limit)`, `create(**kwargs)`, `update(id, **kwargs)`, `delete(id)`, `count()`, `exists(id)`. Repositories do **not** call `session.commit()` — that responsibility belongs to the service/route layer.

### Enhanced Repositories

| Repository          | File                       | Lines | New Methods                                                                                 |
| ------------------- | -------------------------- | ----- | ------------------------------------------------------------------------------------------- |
| UniversityRepo      | `university_repo.py`       | 59    | `search(query, skip, limit)`, `get_by_code_or_raise(code)`                                  |
| DiplomaRepo         | `diploma_repo.py`          | 99    | `search(query, university_id, skip, limit)`, `get_by_diploma_number(number, university_id)` |
| UserRepo            | `user_repo.py`             | 53    | `get_by_university(university_id)`, `get_by_role` now accepts `str \| UserRole`             |
| AuditLogRepo        | `audit_log_repo.py`        | 75    | `get_recent(limit=50)`                                                                      |
| VerificationLogRepo | `verification_log_repo.py` | 87    | `get_stats(days=30)`, `count_today()`                                                       |

`search()` methods use `ilike` with `%query%` patterns. `get_by_code_or_raise` raises `NotFoundException` for clean error handling in services.

## Blockchain Service

Split into four modules under `app/services/blockchain/`:

### Types (`types.py` — 23 lines)

TypedDicts: `DiplomaOnChain` (exists, is_revoked, version, ipfs_hash, issued_by, issued_at, updated_at), `UniversityOnChain` (is_registered, is_active, name, registered_at, diploma_count), `TransactionResult` (tx_hash, block_number, gas_used, status).

### Client (`client.py` — 106 lines)

Singleton `BlockchainClient` that:

- Reads deployment JSON from `DEPLOYMENT_FILE_PATH` (proxy address + ABI)
- Configures `ExtraDataToPOAMiddleware` for POA chains
- `build_and_send_tx(fn, from_address, private_key)` → builds, signs, sends, waits for receipt
- `get_account_key(role)` → returns private key for `BLOCKCHAIN_DEPLOYER_KEY`, `BLOCKCHAIN_MINISTRY_KEY`, or `BLOCKCHAIN_UNIVERSITY_KEY`

### Diploma Ops (`diploma_ops.py` — 107 lines)

`DiplomaBlockchainOps(client)` with synchronous methods (called via `to_thread`):

- `issue(diploma_hash, ipfs_cid, university_address, private_key)` → `TransactionResult`
- `verify(diploma_hash)` → `DiplomaOnChain | None`
- `revoke(diploma_hash, address, private_key)` → `TransactionResult`
- `update(diploma_hash, new_ipfs_cid, address, private_key)` → `TransactionResult`
- `exists(diploma_hash)` → `bool`
- `get_total_diplomas()`, `get_total_revoked()` → `int`

### University Ops (`university_ops.py` — 98 lines)

`UniversityBlockchainOps(client)` with synchronous methods:

- `register(name, wallet_address, private_key)` → `TransactionResult`
- `deactivate(wallet_address, private_key)` / `reactivate(...)` → `TransactionResult`
- `get_info(wallet_address)` → `UniversityOnChain | None`
- `is_active(wallet_address)` → `bool`
- `get_total()`, `get_diploma_count(wallet_address)` → `int`

### Error Mapping (`errors.py` — 34 lines)

`parse_contract_error(error)` parses Solidity revert messages and maps them to Python exceptions: `DiplomaAlreadyExists` → `AlreadyExistsException`, `UniversityNotActive` → `ValidationException`, etc.

## IPFS Service

Under `app/services/ipfs/`:

| File               | Lines | Description                                                        |
| ------------------ | ----- | ------------------------------------------------------------------ |
| `base.py`          | 20    | ABC: `upload_json(data, name)`, `get_json(cid)`, `pin_exists(cid)` |
| `mock_client.py`   | 35    | SHA-256 fake CIDs, stores as `.json` files in `/tmp/ipfs_mock/`    |
| `pinata_client.py` | 24    | Stub for Pinata API (raises `NotImplementedError` on all methods)  |

`IPFSResult` dataclass: `cid: str`, `size: int`, `name: str = ""`.

## Hash Service (`app/services/hash_service.py` — 77 lines)

| Function                                                 | Description                                                           |
| -------------------------------------------------------- | --------------------------------------------------------------------- |
| `generate_diploma_hash(diploma_number, university_code)` | `Web3.solidity_keccak(["string","string"], [...])` — matches Solidity |
| `hash_to_hex(hash_bytes)` → `str`                        | `0x`-prefixed hex string                                              |
| `hex_to_hash(hex_str)` → `bytes`                         | Inverse of `hash_to_hex`                                              |
| `validate_diploma_number(number)` → `bool`               | Regex `^[A-Z]{2}\s\d{7}$`                                             |
| `normalize_diploma_number(number)` → `str`               | Strips + uppercases                                                   |
| `build_diploma_metadata(...)` → `dict`                   | Builds IPFS metadata document                                         |

Legacy compatibility: `compute_diploma_hash(number, series, university_code)` (3-arg), `compute_diploma_hash_hex`, `compute_data_hash`.

## Business Services

### DiplomaService (`app/services/diploma_service.py` — 351 lines)

Constructor: `__init__(diploma_repo, university_repo, audit_repo, verification_repo, blockchain_diploma_ops, ipfs_client)`

| Method                                    | Description                                                                  |
| ----------------------------------------- | ---------------------------------------------------------------------------- |
| `issue_diploma(data, user_id)`            | Validate → hash → upload IPFS → blockchain tx → create DB record + audit log |
| `verify_diploma(number, university_code)` | DB lookup + blockchain verify → log to verification_log                      |
| `verify_by_hash(hex_hash)`                | Direct blockchain verification by hash                                       |
| `revoke_diploma(id, reason, user_id)`     | Status check → blockchain revoke → update DB + audit                         |
| `update_diploma(id, data, user_id)`       | Re-hash → re-upload IPFS → blockchain update → create version + audit        |
| `get_diploma(id)`                         | Single diploma by ID                                                         |
| `list_diplomas(skip, limit, ...)`         | Filtered list with total count                                               |
| `get_diploma_history(id)`                 | Diploma version history                                                      |

### UniversityService (`app/services/university_service.py` — 210 lines)

Constructor: `__init__(university_repo, audit_repo, blockchain_university_ops)`

| Method                                        | Description                                                            |
| --------------------------------------------- | ---------------------------------------------------------------------- |
| `register_university(data, user_id)`          | Uniqueness checks → blockchain register (optional) → create DB + audit |
| `deactivate_university(id, user_id)`          | Status check → blockchain deactivate → update DB + audit               |
| `reactivate_university(id, user_id)`          | Status check → blockchain reactivate → update DB + audit               |
| `get_university(id)`                          | Single university by ID                                                |
| `get_university_by_code(code)`                | Lookup by code (raises if not found)                                   |
| `list_universities(skip, limit, active_only)` | Filtered list with total count                                         |
| `get_blockchain_stats(id)`                    | On-chain stats for a university                                        |

Both services follow the pattern: blockchain failures are **logged but don't block** the database operation (graceful degradation).

## Dependency Injection (`app/api/v1/dependencies.py` — 71 lines)

| Factory                           | Returns                   | Scope                    |
| --------------------------------- | ------------------------- | ------------------------ |
| `get_blockchain_client()`         | `BlockchainClient`        | Singleton (module-level) |
| `get_ipfs_client()`               | `BaseIPFSClient`          | Singleton (module-level) |
| `get_diploma_blockchain_ops()`    | `DiplomaBlockchainOps`    | Per-request              |
| `get_university_blockchain_ops()` | `UniversityBlockchainOps` | Per-request              |
| `get_diploma_service(db)`         | `DiplomaService`          | Per-request              |
| `get_university_service(db)`      | `UniversityService`       | Per-request              |

Clients initialize lazily: `BlockchainClient.initialize()` is called on first access if not already initialized. IPFS client is created via `create_ipfs_client()` (returns Mock or Pinata based on config).

## File Inventory

### Source Files (Sprint 3 — new or modified)

| File                                        | Lines | Status    |
| ------------------------------------------- | ----- | --------- |
| `app/repositories/university_repo.py`       | 59    | Modified  |
| `app/repositories/diploma_repo.py`          | 99    | Modified  |
| `app/repositories/user_repo.py`             | 53    | Modified  |
| `app/repositories/audit_log_repo.py`        | 75    | Modified  |
| `app/repositories/verification_log_repo.py` | 87    | Modified  |
| `app/services/blockchain/types.py`          | 23    | New       |
| `app/services/blockchain/errors.py`         | 34    | New       |
| `app/services/blockchain/client.py`         | 106   | Rewritten |
| `app/services/blockchain/diploma_ops.py`    | 107   | New       |
| `app/services/blockchain/university_ops.py` | 98    | New       |
| `app/services/blockchain/__init__.py`       | 17    | Modified  |
| `app/services/ipfs/base.py`                 | 20    | Modified  |
| `app/services/ipfs/mock_client.py`          | 35    | Modified  |
| `app/services/ipfs/pinata_client.py`        | 24    | Modified  |
| `app/services/ipfs/__init__.py`             | 19    | Modified  |
| `app/services/hash_service.py`              | 77    | Rewritten |
| `app/services/diploma_service.py`           | 351   | Rewritten |
| `app/services/university_service.py`        | 210   | Rewritten |
| `app/services/__init__.py`                  | 21    | Modified  |
| `app/api/v1/dependencies.py`                | 71    | Rewritten |

**Max file: 351 lines** (diploma_service.py) — all files under 500-line limit.

### Test Files

| File                                                    | Lines | Tests                  |
| ------------------------------------------------------- | ----- | ---------------------- |
| `tests/unit/repositories/test_base_repository.py`       | 72    | 11                     |
| `tests/unit/repositories/test_university_repo.py`       | 95    | 14                     |
| `tests/unit/repositories/test_diploma_repo.py`          | 160   | 13                     |
| `tests/unit/repositories/test_user_repo.py`             | 72    | 7                      |
| `tests/unit/repositories/test_audit_log_repo.py`        | 96    | 7                      |
| `tests/unit/repositories/test_verification_log_repo.py` | 94    | 8                      |
| `tests/unit/services/test_hash_service.py`              | 124   | 20                     |
| `tests/unit/services/test_blockchain_client.py`         | 118   | 7                      |
| `tests/unit/services/test_blockchain_diploma_ops.py`    | 101   | 12                     |
| `tests/unit/services/test_blockchain_university_ops.py` | 80    | 10                     |
| `tests/unit/services/test_blockchain_errors.py`         | 37    | 8                      |
| `tests/unit/services/test_ipfs_service.py`              | 60    | 10                     |
| `tests/unit/services/test_diploma_service.py`           | 328   | 21                     |
| `tests/unit/services/test_university_service.py`        | 256   | 22                     |
| **Total**                                               |       | **181** (target: ≥110) |

## Design Patterns

| Pattern                   | Usage                                                                  |
| ------------------------- | ---------------------------------------------------------------------- |
| **Repository**            | Generic base + 5 specific repos; session injected, no commit           |
| **Singleton**             | BlockchainClient and IPFSClient at module level                        |
| **Strategy**              | BaseIPFSClient ABC → MockIPFSClient / PinataIPFSClient                 |
| **Facade**                | DiplomaBlockchainOps / UniversityBlockchainOps wrap raw contract calls |
| **Graceful Degradation**  | Blockchain failures logged, DB operations proceed                      |
| **Constructor Injection** | Services receive all dependencies via `__init__`                       |

## Known Limitations

- **PinataIPFSClient** is a stub — all methods raise `NotImplementedError`
- **No retry logic** for blockchain transactions (web3.py `.wait_for_transaction_receipt` has its own timeout)
- **Repository tests are slow** (~4 sec/test) due to `create_all`/`drop_all` per-test isolation
- **No integration tests** between services and real blockchain/IPFS
- `get_by_role("string")` converts string to enum — invalid strings will raise `ValueError`

## Sprint 4 Preview

- **API Routes**: REST endpoints for diplomas, universities, verification, and stats
- **Authentication**: JWT-based auth with role-based access control middleware
- **Pagination**: Standard cursor/offset pagination with filtering
- **Error Handling**: Uniform error response format across all endpoints
- **OpenAPI**: Auto-generated Swagger/ReDoc documentation
