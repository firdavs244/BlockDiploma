# Sprint 2: Smart Contracts — Completed

## Summary

Sprint 2 implemented the DiplomaRegistry smart contract system using the UUPS proxy pattern for upgradeability. The contract provides university registration, diploma issuance, verification, revocation, and update functionality with role-based access control. All 98 tests pass. Contracts auto-deploy when running `docker compose up --build`.

## Smart Contract Architecture

### Inheritance Chain

```
DiplomaRegistry
  ├── Initializable (OZ)
  ├── AccessControlUpgradeable (OZ)
  ├── UUPSUpgradeable (OZ)
  └── PausableUpgradeable (OZ)
```

The contract uses OpenZeppelin Contracts v5.1 upgradeable libraries. The UUPS (Universal Upgradeable Proxy Standard) pattern stores upgrade logic in the implementation contract, keeping the proxy lightweight. An ERC-1967 proxy delegates all calls to the implementation.

### Storage Layout

```
Slot  Type                                   Variable
─────────────────────────────────────────────────────────
  OZ  AccessControlUpgradeable               _roles (mapping)
  OZ  PausableUpgradeable                    _paused (bool)
  0   mapping(bytes32 => DiplomaRecord)      _diplomas
  1   mapping(address => UniversityRecord)   _universities
  2   uint256                                _totalDiplomas
  3   uint256                                _totalUniversities
  4   uint256                                _totalRevoked
```

**DiplomaRecord struct:**
| Field | Type | Description |
|-----------|---------|---------------------------------------|
| exists | bool | Whether the diploma exists |
| isRevoked | bool | Whether the diploma has been revoked |
| version | uint256 | Version number (starts at 1) |
| ipfsHash | string | IPFS CID for diploma metadata |
| issuedBy | address | University wallet that issued it |
| issuedAt | uint256 | block.timestamp at issuance |
| updatedAt | uint256 | block.timestamp of last modification |

**UniversityRecord struct:**
| Field | Type | Description |
|--------------|---------|-----------------------------|
| isRegistered | bool | Whether registered |
| isActive | bool | Whether active |
| name | string | University name |
| registeredAt | uint256 | Registration timestamp |
| diplomaCount | uint256 | Number of diplomas issued |

## Role Hierarchy

```
DEFAULT_ADMIN_ROLE (0x00)
  ├── Can grant/revoke any role
  ├── Can pause/unpause contract
  ├── Can authorize proxy upgrades
  └── Assigned to deployer at initialization

MINISTRY_ROLE (keccak256("MINISTRY_ROLE"))
  ├── Can register universities
  ├── Can deactivate/reactivate universities
  ├── Can revoke ANY diploma
  └── Assigned to deployer + ministry account

UNIVERSITY_ROLE (keccak256("UNIVERSITY_ROLE"))
  ├── Can issue diplomas (when active)
  ├── Can update own diplomas
  ├── Can revoke own diplomas
  └── Granted automatically on registration
```

## Functions and Access Control

| Function                    | Access Control           | Pausable | Description                                  |
| --------------------------- | ------------------------ | -------- | -------------------------------------------- |
| `initialize`                | `initializer`            | —        | Sets up admin and ministry roles             |
| `registerUniversity`        | MINISTRY_ROLE            | No       | Registers university, grants UNIVERSITY_ROLE |
| `deactivateUniversity`      | MINISTRY_ROLE            | No       | Prevents university from issuing diplomas    |
| `reactivateUniversity`      | MINISTRY_ROLE            | No       | Restores university issuance capability      |
| `issueDiploma`              | UNIVERSITY_ROLE          | Yes      | Creates new diploma record                   |
| `revokeDiploma`             | Issuer OR MINISTRY       | Yes      | Marks diploma as revoked                     |
| `updateDiploma`             | UNIVERSITY_ROLE (issuer) | Yes      | Updates IPFS hash, increments version        |
| `verifyDiploma`             | None (view)              | No       | Returns diploma data — always accessible     |
| `diplomaExists`             | None (view)              | No       | Simple existence check                       |
| `getUniversity`             | None (view)              | No       | Returns university record                    |
| `getTotalDiplomas`          | None (view)              | No       | Total diploma count                          |
| `getTotalUniversities`      | None (view)              | No       | Total university count                       |
| `getTotalRevoked`           | None (view)              | No       | Total revoked count                          |
| `getUniversityDiplomaCount` | None (view)              | No       | Per-university diploma count                 |
| `pause`                     | DEFAULT_ADMIN_ROLE       | —        | Pauses write operations                      |
| `unpause`                   | DEFAULT_ADMIN_ROLE       | —        | Unpauses contract                            |

## Gas Costs (Write Operations)

| Operation            | Min Gas | Max Gas | Avg Gas |
| -------------------- | ------- | ------- | ------- |
| registerUniversity   | 132,156 | 194,220 | 175,414 |
| issueDiploma         | 181,284 | 260,817 | 242,603 |
| revokeDiploma        | 55,139  | 72,359  | 70,745  |
| updateDiploma        | 55,729  | 56,540  | 56,332  |
| deactivateUniversity | —       | —       | 36,142  |
| reactivateUniversity | —       | —       | 36,172  |
| grantRole            | —       | —       | 56,559  |
| revokeRole           | —       | —       | 34,588  |
| pause                | —       | —       | 52,036  |
| unpause              | —       | —       | 30,160  |
| upgradeToAndCall     | —       | —       | 68,029  |

Deployment cost: ~1,873,807 gas (3.1% of block limit).

## Test Coverage

**98 tests, all passing.** Organized in two test files:

### DiplomaRegistry.test.ts (88 tests)

- **Deployment & Initialization** (8 tests): proxy deployment, role assignment, re-init prevention, zero address revert
- **University Management** (21 tests): register, deactivate, reactivate, getUniversity — including all access control and validation checks
- **Diploma Issuance** (14 tests): issue with correct data, event emission, all revert conditions (no role, zero hash, empty IPFS, duplicate, inactive university, paused)
- **Diploma Verification** (7 tests): verify existing/non-existing/revoked, paused access, version tracking, diplomaExists
- **Diploma Revocation** (10 tests): issuer revoke, ministry revoke, cross-university prevention, revert conditions
- **Diploma Update** (10 tests): IPFS hash update, version increment, timestamp update, cross-university prevention, revert conditions
- **Pause/Unpause** (9 tests): admin pause/unpause, unauthorized attempts, effect on each write function, view functions unaffected
- **Statistics** (4 tests): total diplomas, universities, revoked counts, per-university counts
- **Access Control** (5 tests): grant/revoke roles, university registration grants role, non-admin restrictions

### DiplomaRegistry.upgrade.test.ts (10 tests)

- Upgrade by admin / revert by non-admin
- Data preservation: diplomas, universities, total counts
- V2 new functions work after upgrade
- Reinitializer sets version string
- Existing functions continue working
- New diplomas can be issued, old diplomas can be verified

## Deployment Flow

1. `docker compose up --build` starts all services
2. **blockchain** service starts Hardhat node on port 8545
3. **deployer** service waits for blockchain health check
4. Deployer compiles contracts (`npx hardhat compile`)
5. Deployer runs `scripts/deploy.ts --network localhost`:
   - Deploys DiplomaRegistry as UUPS proxy
   - Grants MINISTRY_ROLE to accounts[1]
   - Registers test university "Buxoro Davlat Universiteti" with accounts[2]
   - Saves deployment info to `deployments/localhost.json`
6. Deployer exits successfully
7. **backend** starts (reads contract addresses from `/app/deployments/`)

## Docker Integration

### New Services

- **deployer**: Builds from `./contracts`, runs compile + deploy, exits on success
  - Depends on: blockchain (service_healthy)
  - Environment: `BLOCKCHAIN_RPC_URL=http://blockchain:8545`
  - Volumes: `contract-deployments:/app/deployments`

### Updated Services

- **backend**: Now depends on `deployer` (service_completed_successfully)
  - Additional volume: `contract-deployments:/app/deployments:ro`

### Shared Volume

- `contract-deployments`: Written by deployer, read by backend (read-only)

### Makefile Targets

| Target                   | Description                              |
| ------------------------ | ---------------------------------------- |
| `make test-contracts`    | Run contract tests in isolated container |
| `make compile-contracts` | Compile contracts                        |
| `make deploy-contracts`  | Deploy contracts to running blockchain   |
| `make contract-console`  | Open Hardhat console on blockchain node  |
| `make redeploy`          | Force rebuild and redeploy contracts     |

## Deployment Output (deployments/localhost.json)

The deploy script saves a JSON file containing:

- Network info (name, chainId)
- Contract addresses (proxy + implementation)
- Full ABI array
- Role assignments (admin, ministry, test university)
- Account details (addresses + private keys for Hardhat dev accounts)

The backend reads this file to configure its blockchain service in Sprint 3.

## Key Security Measures

1. **UUPS Proxy Pattern**: Only DEFAULT_ADMIN_ROLE can authorize upgrades via `_authorizeUpgrade`
2. **Role-Based Access Control**: Three-tier RBAC (admin → ministry → university)
3. **Custom Errors**: Gas-efficient error handling with descriptive error types
4. **Pausable**: Emergency stop mechanism for all write operations; view functions remain accessible
5. **Input Validation**: Zero address checks, empty string checks, duplicate prevention
6. **Cross-University Protection**: Universities can only update/revoke their own diplomas
7. **Ministry Override**: Ministry can revoke any diploma regardless of issuer
8. **Deactivation Without Revocation**: Deactivated universities keep UNIVERSITY_ROLE (can still manage existing diplomas) but cannot issue new ones

## Files Created/Modified

### Created

- `contracts/contracts/DiplomaRegistry.sol` — Main contract (290 lines)
- `contracts/contracts/DiplomaRegistryV2.sol` — Minimal upgrade for testing
- `contracts/contracts/interfaces/IDiplomaRegistry.sol` — Interface
- `contracts/scripts/deploy.ts` — Deployment script
- `contracts/scripts/helpers.ts` — Deploy utilities
- `contracts/test/DiplomaRegistry.test.ts` — 88 tests
- `contracts/test/DiplomaRegistry.upgrade.test.ts` — 10 tests
- `contracts/test/helpers/setup.ts` — Test fixtures and constants
- `contracts/deployments/.gitkeep` — Deployment output directory

### Modified

- `contracts/package.json` — Added `@openzeppelin/contracts` dependency
- `contracts/hardhat.config.ts` — Added `@openzeppelin/hardhat-upgrades` import, env-based localhost URL, gas reporter
- `contracts/Dockerfile` — Added pre-compilation step
- `docker-compose.yml` — Added deployer service, shared volume, backend dependency on deployer
- `Makefile` — Added contract-related targets

## Known Limitations

1. **No ReentrancyGuard**: OpenZeppelin v5 removed `ReentrancyGuardUpgradeable`. The non-upgradeable version uses a constructor (incompatible with proxies). Since the contract makes no external calls, reentrancy is not a risk.
2. **No event indexing for off-chain queries**: Events are indexed by hash and address, but no subgraph or event indexer is configured.
3. **Hardhat dev keys in deployment JSON**: The `localhost.json` contains well-known Hardhat private keys — these must NEVER be used in production.
4. **No diploma data migration**: If the storage layout needs to change in a future upgrade, a data migration strategy is needed.
5. **Gas costs on Polygon**: Actual gas costs will depend on Polygon gas prices; the gas unit costs above are from Hardhat local testing.

## What Sprint 3 Needs to Do

1. **Backend Blockchain Service**: Create a Python service that connects to the deployed contract using web3.py, reads `deployments/localhost.json` for addresses and ABI, and wraps all contract functions in async Python methods.
2. **IPFS Service**: Integrate Pinata or similar IPFS pinning service for storing encrypted diploma metadata, generating CIDs to store on-chain.
3. **Authentication & JWT**: Implement JWT-based authentication in FastAPI, mapping users to their blockchain roles.
4. **API Endpoints**: Wire up the placeholder route files (diplomas, universities, auth) to the blockchain and IPFS services.
5. **Transaction Management**: Handle nonce management, gas estimation, and transaction receipt polling in the backend.
6. **Error Mapping**: Map Solidity custom errors to appropriate HTTP error responses.
