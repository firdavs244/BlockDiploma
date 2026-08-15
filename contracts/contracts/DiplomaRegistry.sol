// SPDX-License-Identifier: MIT
pragma solidity ^0.8.28;

import "@openzeppelin/contracts-upgradeable/access/AccessControlUpgradeable.sol";
import "@openzeppelin/contracts-upgradeable/proxy/utils/Initializable.sol";
import "@openzeppelin/contracts-upgradeable/proxy/utils/UUPSUpgradeable.sol";
import "@openzeppelin/contracts-upgradeable/utils/PausableUpgradeable.sol";

/// @title DiplomaRegistry
/// @notice Blockchain-based diploma verification system for Uzbekistan universities.
///         Uses UUPS proxy pattern for upgradeability and role-based access control.
/// @dev Inherits OpenZeppelin upgradeable contracts for proxy-safe operation.
contract DiplomaRegistry is
    Initializable,
    AccessControlUpgradeable,
    UUPSUpgradeable,
    PausableUpgradeable
{
    // ─── Roles ───────────────────────────────────────────────────────
    bytes32 public constant MINISTRY_ROLE = keccak256("MINISTRY_ROLE");
    bytes32 public constant UNIVERSITY_ROLE = keccak256("UNIVERSITY_ROLE");

    // ─── Custom Errors ───────────────────────────────────────────────
    error UniversityAlreadyRegistered(address wallet);
    error UniversityNotRegistered(address wallet);
    error UniversityNotActive(address wallet);
    error DiplomaAlreadyExists(bytes32 diplomaHash);
    error DiplomaNotFound(bytes32 diplomaHash);
    error DiplomaAlreadyRevoked(bytes32 diplomaHash);
    error NotDiplomaIssuer(bytes32 diplomaHash, address caller);
    error EmptyHash();
    error EmptyIpfsHash();
    error EmptyName();
    error ZeroAddress();

    // ─── Structs ─────────────────────────────────────────────────────
    struct DiplomaRecord {
        bool exists;
        bool isRevoked;
        uint256 version;
        string ipfsHash;
        address issuedBy;
        uint256 issuedAt;
        uint256 updatedAt;
    }

    struct UniversityRecord {
        bool isRegistered;
        bool isActive;
        string name;
        uint256 registeredAt;
        uint256 diplomaCount;
    }

    // ─── Storage ─────────────────────────────────────────────────────
    mapping(bytes32 => DiplomaRecord) private _diplomas;
    mapping(address => UniversityRecord) private _universities;
    uint256 private _totalDiplomas;
    uint256 private _totalUniversities;
    uint256 private _totalRevoked;

    // ─── Events ──────────────────────────────────────────────────────
    event DiplomaIssued(
        bytes32 indexed diplomaHash,
        address indexed university,
        string ipfsHash,
        uint256 timestamp
    );

    event DiplomaRevoked(
        bytes32 indexed diplomaHash,
        address indexed revokedBy,
        string reason,
        uint256 timestamp
    );

    event DiplomaUpdated(
        bytes32 indexed diplomaHash,
        address indexed updatedBy,
        uint256 newVersion,
        string newIpfsHash,
        uint256 timestamp
    );

    event UniversityRegistered(
        address indexed university,
        string name,
        uint256 timestamp
    );

    event UniversityDeactivated(
        address indexed university,
        uint256 timestamp
    );

    event UniversityReactivated(
        address indexed university,
        uint256 timestamp
    );

    // ─── Initializer ─────────────────────────────────────────────────

    /// @notice Initializes the contract with the default admin.
    /// @param defaultAdmin Address that receives DEFAULT_ADMIN_ROLE and MINISTRY_ROLE.
    function initialize(address defaultAdmin) public initializer {
        if (defaultAdmin == address(0)) revert ZeroAddress();
        __AccessControl_init();
        __Pausable_init();
        _grantRole(DEFAULT_ADMIN_ROLE, defaultAdmin);
        _grantRole(MINISTRY_ROLE, defaultAdmin);
    }

    // ─── UUPS Authorization ──────────────────────────────────────────

    /// @notice Authorizes contract upgrades. Only DEFAULT_ADMIN_ROLE can upgrade.
    /// @param newImplementation Address of the new implementation contract.
    function _authorizeUpgrade(
        address newImplementation
    ) internal override onlyRole(DEFAULT_ADMIN_ROLE) {}

    // ─── University Management ───────────────────────────────────────

    /// @notice Registers a new university in the system.
    /// @param wallet The Ethereum address of the university.
    /// @param name The official name of the university.
    function registerUniversity(
        address wallet,
        string calldata name
    ) external onlyRole(MINISTRY_ROLE) {
        if (wallet == address(0)) revert ZeroAddress();
        if (bytes(name).length == 0) revert EmptyName();
        if (_universities[wallet].isRegistered)
            revert UniversityAlreadyRegistered(wallet);

        _universities[wallet] = UniversityRecord({
            isRegistered: true,
            isActive: true,
            name: name,
            registeredAt: block.timestamp,
            diplomaCount: 0
        });

        _grantRole(UNIVERSITY_ROLE, wallet);
        _totalUniversities++;

        emit UniversityRegistered(wallet, name, block.timestamp);
    }

    /// @notice Deactivates a registered university. Prevents new diploma issuance.
    /// @param wallet The Ethereum address of the university to deactivate.
    function deactivateUniversity(
        address wallet
    ) external onlyRole(MINISTRY_ROLE) {
        if (!_universities[wallet].isRegistered)
            revert UniversityNotRegistered(wallet);
        if (!_universities[wallet].isActive)
            revert UniversityNotActive(wallet);

        _universities[wallet].isActive = false;

        emit UniversityDeactivated(wallet, block.timestamp);
    }

    /// @notice Reactivates a previously deactivated university.
    /// @param wallet The Ethereum address of the university to reactivate.
    function reactivateUniversity(
        address wallet
    ) external onlyRole(MINISTRY_ROLE) {
        if (!_universities[wallet].isRegistered)
            revert UniversityNotRegistered(wallet);
        if (_universities[wallet].isActive)
            revert UniversityNotActive(wallet);

        _universities[wallet].isActive = true;

        emit UniversityReactivated(wallet, block.timestamp);
    }

    // ─── Diploma Operations ──────────────────────────────────────────

    /// @notice Issues a new diploma on the blockchain.
    /// @param diplomaHash The unique hash identifying this diploma.
    /// @param ipfsHash The IPFS content identifier for the diploma metadata.
    function issueDiploma(
        bytes32 diplomaHash,
        string calldata ipfsHash
    ) external onlyRole(UNIVERSITY_ROLE) whenNotPaused {
        if (diplomaHash == bytes32(0)) revert EmptyHash();
        if (bytes(ipfsHash).length == 0) revert EmptyIpfsHash();
        if (_diplomas[diplomaHash].exists)
            revert DiplomaAlreadyExists(diplomaHash);
        if (!_universities[msg.sender].isActive)
            revert UniversityNotActive(msg.sender);

        _diplomas[diplomaHash] = DiplomaRecord({
            exists: true,
            isRevoked: false,
            version: 1,
            ipfsHash: ipfsHash,
            issuedBy: msg.sender,
            issuedAt: block.timestamp,
            updatedAt: block.timestamp
        });

        _totalDiplomas++;
        _universities[msg.sender].diplomaCount++;

        emit DiplomaIssued(diplomaHash, msg.sender, ipfsHash, block.timestamp);
    }

    /// @notice Revokes an existing diploma. Can be called by the issuing university or ministry.
    /// @param diplomaHash The unique hash of the diploma to revoke.
    /// @param reason The reason for revocation.
    function revokeDiploma(
        bytes32 diplomaHash,
        string calldata reason
    ) external whenNotPaused {
        if (!_diplomas[diplomaHash].exists)
            revert DiplomaNotFound(diplomaHash);
        if (_diplomas[diplomaHash].isRevoked)
            revert DiplomaAlreadyRevoked(diplomaHash);

        bool isIssuer = hasRole(UNIVERSITY_ROLE, msg.sender) &&
            _diplomas[diplomaHash].issuedBy == msg.sender;
        bool isMinistry = hasRole(MINISTRY_ROLE, msg.sender);

        if (!isIssuer && !isMinistry)
            revert NotDiplomaIssuer(diplomaHash, msg.sender);

        _diplomas[diplomaHash].isRevoked = true;
        _diplomas[diplomaHash].updatedAt = block.timestamp;
        _totalRevoked++;

        emit DiplomaRevoked(diplomaHash, msg.sender, reason, block.timestamp);
    }

    /// @notice Updates the IPFS hash of an existing diploma. Only the original issuer can update.
    /// @param diplomaHash The unique hash of the diploma to update.
    /// @param newIpfsHash The new IPFS content identifier.
    function updateDiploma(
        bytes32 diplomaHash,
        string calldata newIpfsHash
    ) external onlyRole(UNIVERSITY_ROLE) whenNotPaused {
        if (!_diplomas[diplomaHash].exists)
            revert DiplomaNotFound(diplomaHash);
        if (_diplomas[diplomaHash].isRevoked)
            revert DiplomaAlreadyRevoked(diplomaHash);
        if (bytes(newIpfsHash).length == 0) revert EmptyIpfsHash();
        if (_diplomas[diplomaHash].issuedBy != msg.sender)
            revert NotDiplomaIssuer(diplomaHash, msg.sender);

        _diplomas[diplomaHash].version++;
        _diplomas[diplomaHash].ipfsHash = newIpfsHash;
        _diplomas[diplomaHash].updatedAt = block.timestamp;

        emit DiplomaUpdated(
            diplomaHash,
            msg.sender,
            _diplomas[diplomaHash].version,
            newIpfsHash,
            block.timestamp
        );
    }

    // ─── View Functions ──────────────────────────────────────────────

    /// @notice Verifies a diploma by its hash. Free to call (view function).
    /// @param diplomaHash The unique hash of the diploma to verify.
    /// @return exists Whether the diploma exists.
    /// @return isRevoked Whether the diploma has been revoked.
    /// @return version The current version number.
    /// @return ipfsHash The IPFS content identifier.
    /// @return issuedBy The university that issued the diploma.
    /// @return issuedAt The timestamp when the diploma was first issued.
    function verifyDiploma(
        bytes32 diplomaHash
    )
        external
        view
        returns (
            bool exists,
            bool isRevoked,
            uint256 version,
            string memory ipfsHash,
            address issuedBy,
            uint256 issuedAt
        )
    {
        DiplomaRecord storage d = _diplomas[diplomaHash];
        return (
            d.exists,
            d.isRevoked,
            d.version,
            d.ipfsHash,
            d.issuedBy,
            d.issuedAt
        );
    }

    /// @notice Checks if a diploma exists.
    /// @param diplomaHash The unique hash to check.
    /// @return True if the diploma exists.
    function diplomaExists(
        bytes32 diplomaHash
    ) external view returns (bool) {
        return _diplomas[diplomaHash].exists;
    }

    /// @notice Returns the full university record for a given address.
    /// @param wallet The university address to look up.
    /// @return The UniversityRecord struct.
    function getUniversity(
        address wallet
    ) external view returns (UniversityRecord memory) {
        return _universities[wallet];
    }

    /// @notice Returns the total number of diplomas issued.
    /// @return The total diploma count.
    function getTotalDiplomas() external view returns (uint256) {
        return _totalDiplomas;
    }

    /// @notice Returns the total number of registered universities.
    /// @return The total university count.
    function getTotalUniversities() external view returns (uint256) {
        return _totalUniversities;
    }

    /// @notice Returns the total number of revoked diplomas.
    /// @return The total revoked count.
    function getTotalRevoked() external view returns (uint256) {
        return _totalRevoked;
    }

    /// @notice Returns the number of diplomas issued by a specific university.
    /// @param wallet The university address to query.
    /// @return The diploma count for that university.
    function getUniversityDiplomaCount(
        address wallet
    ) external view returns (uint256) {
        return _universities[wallet].diplomaCount;
    }

    // ─── Admin Functions ─────────────────────────────────────────────

    /// @notice Pauses the contract. Only DEFAULT_ADMIN_ROLE can call.
    function pause() external onlyRole(DEFAULT_ADMIN_ROLE) {
        _pause();
    }

    /// @notice Unpauses the contract. Only DEFAULT_ADMIN_ROLE can call.
    function unpause() external onlyRole(DEFAULT_ADMIN_ROLE) {
        _unpause();
    }
}
