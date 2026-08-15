// SPDX-License-Identifier: MIT
pragma solidity ^0.8.28;

import "./DiplomaRegistry.sol";

/// @title DiplomaRegistryV2
/// @notice Minimal upgrade contract for testing UUPS proxy upgradeability.
/// @dev Adds a contract version string. NOT for production use.
contract DiplomaRegistryV2 is DiplomaRegistry {
    // New storage variable — MUST be after all V1 storage slots
    string private _contractVersion;

    /// @notice Reinitializer for V2. Sets the contract version to "2.0.0".
    function initializeV2() public reinitializer(2) {
        _contractVersion = "2.0.0";
    }

    /// @notice Sets the contract version string.
    /// @param ver The version string to set.
    function setVersion(
        string calldata ver
    ) external onlyRole(DEFAULT_ADMIN_ROLE) {
        _contractVersion = ver;
    }

    /// @notice Returns the contract version string.
    /// @return The current version string.
    function getContractVersion() external view returns (string memory) {
        return _contractVersion;
    }
}
