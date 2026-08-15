// SPDX-License-Identifier: MIT
pragma solidity ^0.8.28;

/// @title IDiplomaRegistry
/// @notice Interface for the DiplomaRegistry contract
interface IDiplomaRegistry {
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

    // ─── University Management ───────────────────────────────────────
    function registerUniversity(address wallet, string calldata name) external;
    function deactivateUniversity(address wallet) external;
    function reactivateUniversity(address wallet) external;

    // ─── Diploma Operations ──────────────────────────────────────────
    function issueDiploma(bytes32 diplomaHash, string calldata ipfsHash) external;
    function revokeDiploma(bytes32 diplomaHash, string calldata reason) external;
    function updateDiploma(bytes32 diplomaHash, string calldata newIpfsHash) external;

    // ─── View Functions ──────────────────────────────────────────────
    function verifyDiploma(bytes32 diplomaHash)
        external
        view
        returns (
            bool exists,
            bool isRevoked,
            uint256 version,
            string memory ipfsHash,
            address issuedBy,
            uint256 issuedAt
        );

    function diplomaExists(bytes32 diplomaHash) external view returns (bool);
    function getUniversity(address wallet) external view returns (UniversityRecord memory);
    function getTotalDiplomas() external view returns (uint256);
    function getTotalUniversities() external view returns (uint256);
    function getTotalRevoked() external view returns (uint256);
    function getUniversityDiplomaCount(address wallet) external view returns (uint256);

    // ─── Admin Functions ─────────────────────────────────────────────
    function pause() external;
    function unpause() external;
}
