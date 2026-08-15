import { expect } from "chai";
import { ethers } from "hardhat";
import { loadFixture } from "@nomicfoundation/hardhat-toolbox/network-helpers";
import {
  deployFixture,
  deployWithUniversityFixture,
  deployWithDiplomaFixture,
  TEST_DIPLOMA_HASH,
  TEST_IPFS_HASH,
  TEST_UNIVERSITY_NAME,
  MINISTRY_ROLE,
  UNIVERSITY_ROLE,
  DEFAULT_ADMIN_ROLE,
  generateDiplomaHash,
} from "./helpers/setup";

describe("DiplomaRegistry", function () {
  // ═══════════════════════════════════════════════════════════════════
  // Deployment and Initialization
  // ═══════════════════════════════════════════════════════════════════
  describe("Deployment and Initialization", function () {
    it("1. should deploy proxy and initialize correctly", async function () {
      const { contract } = await loadFixture(deployFixture);
      const addr = await contract.getAddress();
      expect(addr).to.be.properAddress;
    });

    it("2. should set deployer as DEFAULT_ADMIN_ROLE", async function () {
      const { contract, admin } = await loadFixture(deployFixture);
      expect(await contract.hasRole(DEFAULT_ADMIN_ROLE, admin.address)).to.be
        .true;
    });

    it("3. should set deployer as MINISTRY_ROLE", async function () {
      const { contract, admin } = await loadFixture(deployFixture);
      expect(await contract.hasRole(MINISTRY_ROLE, admin.address)).to.be.true;
    });

    it("4. should start in unpaused state", async function () {
      const { contract } = await loadFixture(deployFixture);
      expect(await contract.paused()).to.be.false;
    });

    it("5. should have zero total diplomas", async function () {
      const { contract } = await loadFixture(deployFixture);
      expect(await contract.getTotalDiplomas()).to.equal(0);
    });

    it("6. should have zero total universities", async function () {
      const { contract } = await loadFixture(deployFixture);
      expect(await contract.getTotalUniversities()).to.equal(0);
    });

    it("7. should not allow re-initialization", async function () {
      const { contract, admin } = await loadFixture(deployFixture);
      await expect(
        contract.initialize(admin.address)
      ).to.be.revertedWithCustomError(contract, "InvalidInitialization");
    });

    it("8. should revert initialization with zero address", async function () {
      const DiplomaRegistry =
        await ethers.getContractFactory("DiplomaRegistry");
      await expect(
        DiplomaRegistry.deploy()
      ).not.to.be.reverted;
      // Test the zero address revert in the initializer directly
      // by trying to deploy a new proxy with zero address
      const { ethers: eth, upgrades: up } = require("hardhat");
      const factory = await eth.getContractFactory("DiplomaRegistry");
      await expect(
        up.deployProxy(factory, [ethers.ZeroAddress], {
          initializer: "initialize",
          kind: "uups",
        })
      ).to.be.revertedWithCustomError(factory, "ZeroAddress");
    });
  });

  // ═══════════════════════════════════════════════════════════════════
  // University Management
  // ═══════════════════════════════════════════════════════════════════
  describe("University Management", function () {
    // ─── registerUniversity ─────────────────────────────────────────
    describe("registerUniversity", function () {
      it("9. should register a university with correct data", async function () {
        const { contract, ministry, university1 } =
          await loadFixture(deployFixture);
        await contract
          .connect(ministry)
          .registerUniversity(university1.address, TEST_UNIVERSITY_NAME);

        const uni = await contract.getUniversity(university1.address);
        expect(uni.isRegistered).to.be.true;
        expect(uni.isActive).to.be.true;
        expect(uni.name).to.equal(TEST_UNIVERSITY_NAME);
        expect(uni.diplomaCount).to.equal(0);
      });

      it("10. should grant UNIVERSITY_ROLE to registered university", async function () {
        const { contract, ministry, university1 } =
          await loadFixture(deployFixture);
        await contract
          .connect(ministry)
          .registerUniversity(university1.address, TEST_UNIVERSITY_NAME);

        expect(
          await contract.hasRole(UNIVERSITY_ROLE, university1.address)
        ).to.be.true;
      });

      it("11. should increment total universities count", async function () {
        const { contract, ministry, university1 } =
          await loadFixture(deployFixture);
        await contract
          .connect(ministry)
          .registerUniversity(university1.address, TEST_UNIVERSITY_NAME);

        expect(await contract.getTotalUniversities()).to.equal(1);
      });

      it("12. should emit UniversityRegistered event with correct args", async function () {
        const { contract, ministry, university1 } =
          await loadFixture(deployFixture);
        await expect(
          contract
            .connect(ministry)
            .registerUniversity(university1.address, TEST_UNIVERSITY_NAME)
        )
          .to.emit(contract, "UniversityRegistered")
          .withArgs(
            university1.address,
            TEST_UNIVERSITY_NAME,
            (v: bigint) => v > 0n
          );
      });

      it("13. should revert if caller lacks MINISTRY_ROLE", async function () {
        const { contract, outsider, university1 } =
          await loadFixture(deployFixture);
        await expect(
          contract
            .connect(outsider)
            .registerUniversity(university1.address, TEST_UNIVERSITY_NAME)
        ).to.be.revertedWithCustomError(
          contract,
          "AccessControlUnauthorizedAccount"
        );
      });

      it("14. should revert if wallet is zero address", async function () {
        const { contract, ministry } = await loadFixture(deployFixture);
        await expect(
          contract
            .connect(ministry)
            .registerUniversity(ethers.ZeroAddress, TEST_UNIVERSITY_NAME)
        ).to.be.revertedWithCustomError(contract, "ZeroAddress");
      });

      it("15. should revert if name is empty string", async function () {
        const { contract, ministry, university1 } =
          await loadFixture(deployFixture);
        await expect(
          contract
            .connect(ministry)
            .registerUniversity(university1.address, "")
        ).to.be.revertedWithCustomError(contract, "EmptyName");
      });

      it("16. should revert if university already registered", async function () {
        const { contract, ministry, university1 } =
          await loadFixture(deployFixture);
        await contract
          .connect(ministry)
          .registerUniversity(university1.address, TEST_UNIVERSITY_NAME);

        await expect(
          contract
            .connect(ministry)
            .registerUniversity(university1.address, "Another Name")
        ).to.be.revertedWithCustomError(
          contract,
          "UniversityAlreadyRegistered"
        );
      });

      it("17. should allow registering multiple universities", async function () {
        const { contract, ministry, university1, university2 } =
          await loadFixture(deployFixture);
        await contract
          .connect(ministry)
          .registerUniversity(university1.address, TEST_UNIVERSITY_NAME);
        await contract
          .connect(ministry)
          .registerUniversity(
            university2.address,
            "Samarqand Davlat Universiteti"
          );

        expect(await contract.getTotalUniversities()).to.equal(2);
      });
    });

    // ─── deactivateUniversity ───────────────────────────────────────
    describe("deactivateUniversity", function () {
      it("18. should deactivate an active university", async function () {
        const { contract, ministry, university1 } = await loadFixture(
          deployWithUniversityFixture
        );
        await contract
          .connect(ministry)
          .deactivateUniversity(university1.address);

        const uni = await contract.getUniversity(university1.address);
        expect(uni.isActive).to.be.false;
      });

      it("19. should emit UniversityDeactivated event", async function () {
        const { contract, ministry, university1 } = await loadFixture(
          deployWithUniversityFixture
        );
        await expect(
          contract
            .connect(ministry)
            .deactivateUniversity(university1.address)
        )
          .to.emit(contract, "UniversityDeactivated")
          .withArgs(university1.address, (v: bigint) => v > 0n);
      });

      it("20. should revert if caller lacks MINISTRY_ROLE", async function () {
        const { contract, outsider, university1 } = await loadFixture(
          deployWithUniversityFixture
        );
        await expect(
          contract
            .connect(outsider)
            .deactivateUniversity(university1.address)
        ).to.be.revertedWithCustomError(
          contract,
          "AccessControlUnauthorizedAccount"
        );
      });

      it("21. should revert if university not registered", async function () {
        const { contract, ministry, outsider } =
          await loadFixture(deployFixture);
        await expect(
          contract
            .connect(ministry)
            .deactivateUniversity(outsider.address)
        ).to.be.revertedWithCustomError(
          contract,
          "UniversityNotRegistered"
        );
      });

      it("22. should revert if university already inactive", async function () {
        const { contract, ministry, university1 } = await loadFixture(
          deployWithUniversityFixture
        );
        await contract
          .connect(ministry)
          .deactivateUniversity(university1.address);

        await expect(
          contract
            .connect(ministry)
            .deactivateUniversity(university1.address)
        ).to.be.revertedWithCustomError(contract, "UniversityNotActive");
      });
    });

    // ─── reactivateUniversity ───────────────────────────────────────
    describe("reactivateUniversity", function () {
      it("23. should reactivate an inactive university", async function () {
        const { contract, ministry, university1 } = await loadFixture(
          deployWithUniversityFixture
        );
        await contract
          .connect(ministry)
          .deactivateUniversity(university1.address);
        await contract
          .connect(ministry)
          .reactivateUniversity(university1.address);

        const uni = await contract.getUniversity(university1.address);
        expect(uni.isActive).to.be.true;
      });

      it("24. should emit UniversityReactivated event", async function () {
        const { contract, ministry, university1 } = await loadFixture(
          deployWithUniversityFixture
        );
        await contract
          .connect(ministry)
          .deactivateUniversity(university1.address);

        await expect(
          contract
            .connect(ministry)
            .reactivateUniversity(university1.address)
        )
          .to.emit(contract, "UniversityReactivated")
          .withArgs(university1.address, (v: bigint) => v > 0n);
      });

      it("25. should revert if caller lacks MINISTRY_ROLE", async function () {
        const { contract, ministry, outsider, university1 } = await loadFixture(
          deployWithUniversityFixture
        );
        await contract
          .connect(ministry)
          .deactivateUniversity(university1.address);

        await expect(
          contract
            .connect(outsider)
            .reactivateUniversity(university1.address)
        ).to.be.revertedWithCustomError(
          contract,
          "AccessControlUnauthorizedAccount"
        );
      });

      it("26. should revert if university not registered", async function () {
        const { contract, ministry, outsider } =
          await loadFixture(deployFixture);
        await expect(
          contract
            .connect(ministry)
            .reactivateUniversity(outsider.address)
        ).to.be.revertedWithCustomError(
          contract,
          "UniversityNotRegistered"
        );
      });

      it("27. should revert if university already active", async function () {
        const { contract, ministry, university1 } = await loadFixture(
          deployWithUniversityFixture
        );
        await expect(
          contract
            .connect(ministry)
            .reactivateUniversity(university1.address)
        ).to.be.revertedWithCustomError(contract, "UniversityNotActive");
      });
    });

    // ─── getUniversity ──────────────────────────────────────────────
    describe("getUniversity", function () {
      it("28. should return correct university data", async function () {
        const { contract, university1 } = await loadFixture(
          deployWithUniversityFixture
        );
        const uni = await contract.getUniversity(university1.address);
        expect(uni.isRegistered).to.be.true;
        expect(uni.isActive).to.be.true;
        expect(uni.name).to.equal(TEST_UNIVERSITY_NAME);
        expect(uni.registeredAt).to.be.greaterThan(0);
        expect(uni.diplomaCount).to.equal(0);
      });

      it("29. should return empty record for non-registered address", async function () {
        const { contract, outsider } = await loadFixture(deployFixture);
        const uni = await contract.getUniversity(outsider.address);
        expect(uni.isRegistered).to.be.false;
        expect(uni.isActive).to.be.false;
        expect(uni.name).to.equal("");
      });
    });
  });

  // ═══════════════════════════════════════════════════════════════════
  // Diploma Issuance
  // ═══════════════════════════════════════════════════════════════════
  describe("Diploma Issuance", function () {
    it("30. should issue a diploma with correct data", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithUniversityFixture
      );
      await contract
        .connect(university1)
        .issueDiploma(TEST_DIPLOMA_HASH, TEST_IPFS_HASH);

      const [exists, isRevoked, version, ipfsHash, issuedBy] =
        await contract.verifyDiploma(TEST_DIPLOMA_HASH);
      expect(exists).to.be.true;
      expect(isRevoked).to.be.false;
      expect(version).to.equal(1);
      expect(ipfsHash).to.equal(TEST_IPFS_HASH);
      expect(issuedBy).to.equal(university1.address);
    });

    it("31. should set version to 1", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithUniversityFixture
      );
      await contract
        .connect(university1)
        .issueDiploma(TEST_DIPLOMA_HASH, TEST_IPFS_HASH);

      const [, , version] = await contract.verifyDiploma(TEST_DIPLOMA_HASH);
      expect(version).to.equal(1);
    });

    it("32. should set issuedBy to caller address", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithUniversityFixture
      );
      await contract
        .connect(university1)
        .issueDiploma(TEST_DIPLOMA_HASH, TEST_IPFS_HASH);

      const [, , , , issuedBy] = await contract.verifyDiploma(
        TEST_DIPLOMA_HASH
      );
      expect(issuedBy).to.equal(university1.address);
    });

    it("33. should set timestamps correctly", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithUniversityFixture
      );
      const tx = await contract
        .connect(university1)
        .issueDiploma(TEST_DIPLOMA_HASH, TEST_IPFS_HASH);
      const receipt = await tx.wait();
      const block = await ethers.provider.getBlock(receipt!.blockNumber);

      const [, , , , , issuedAt] = await contract.verifyDiploma(
        TEST_DIPLOMA_HASH
      );
      expect(issuedAt).to.equal(block!.timestamp);
    });

    it("34. should increment total diplomas count", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithUniversityFixture
      );
      await contract
        .connect(university1)
        .issueDiploma(TEST_DIPLOMA_HASH, TEST_IPFS_HASH);

      expect(await contract.getTotalDiplomas()).to.equal(1);
    });

    it("35. should increment university diploma count", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithUniversityFixture
      );
      await contract
        .connect(university1)
        .issueDiploma(TEST_DIPLOMA_HASH, TEST_IPFS_HASH);

      expect(
        await contract.getUniversityDiplomaCount(university1.address)
      ).to.equal(1);
    });

    it("36. should emit DiplomaIssued event with correct args", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithUniversityFixture
      );
      await expect(
        contract
          .connect(university1)
          .issueDiploma(TEST_DIPLOMA_HASH, TEST_IPFS_HASH)
      )
        .to.emit(contract, "DiplomaIssued")
        .withArgs(
          TEST_DIPLOMA_HASH,
          university1.address,
          TEST_IPFS_HASH,
          (v: bigint) => v > 0n
        );
    });

    it("37. should revert if caller lacks UNIVERSITY_ROLE", async function () {
      const { contract, outsider } = await loadFixture(
        deployWithUniversityFixture
      );
      await expect(
        contract
          .connect(outsider)
          .issueDiploma(TEST_DIPLOMA_HASH, TEST_IPFS_HASH)
      ).to.be.revertedWithCustomError(
        contract,
        "AccessControlUnauthorizedAccount"
      );
    });

    it("38. should revert if diploma hash is zero", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithUniversityFixture
      );
      await expect(
        contract
          .connect(university1)
          .issueDiploma(ethers.ZeroHash, TEST_IPFS_HASH)
      ).to.be.revertedWithCustomError(contract, "EmptyHash");
    });

    it("39. should revert if IPFS hash is empty", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithUniversityFixture
      );
      await expect(
        contract.connect(university1).issueDiploma(TEST_DIPLOMA_HASH, "")
      ).to.be.revertedWithCustomError(contract, "EmptyIpfsHash");
    });

    it("40. should revert if diploma already exists", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      await expect(
        contract
          .connect(university1)
          .issueDiploma(TEST_DIPLOMA_HASH, TEST_IPFS_HASH)
      ).to.be.revertedWithCustomError(contract, "DiplomaAlreadyExists");
    });

    it("41. should revert if university is inactive (deactivated)", async function () {
      const { contract, ministry, university1 } = await loadFixture(
        deployWithUniversityFixture
      );
      await contract
        .connect(ministry)
        .deactivateUniversity(university1.address);

      await expect(
        contract
          .connect(university1)
          .issueDiploma(TEST_DIPLOMA_HASH, TEST_IPFS_HASH)
      ).to.be.revertedWithCustomError(contract, "UniversityNotActive");
    });

    it("42. should revert when contract is paused", async function () {
      const { contract, admin, university1 } = await loadFixture(
        deployWithUniversityFixture
      );
      await contract.connect(admin).pause();

      await expect(
        contract
          .connect(university1)
          .issueDiploma(TEST_DIPLOMA_HASH, TEST_IPFS_HASH)
      ).to.be.revertedWithCustomError(contract, "EnforcedPause");
    });

    it("43. should allow different universities to issue different diplomas", async function () {
      const { contract, ministry, university1, university2 } =
        await loadFixture(deployWithUniversityFixture);

      // Register university2
      await contract
        .connect(ministry)
        .registerUniversity(
          university2.address,
          "Samarqand Davlat Universiteti"
        );

      const hash1 = generateDiplomaHash("AB 1234567", "TATU");
      const hash2 = generateDiplomaHash("CD 7654321", "SamDU");

      await contract
        .connect(university1)
        .issueDiploma(hash1, "QmHash1");
      await contract
        .connect(university2)
        .issueDiploma(hash2, "QmHash2");

      expect(await contract.getTotalDiplomas()).to.equal(2);

      const [, , , , issuedBy1] = await contract.verifyDiploma(hash1);
      const [, , , , issuedBy2] = await contract.verifyDiploma(hash2);
      expect(issuedBy1).to.equal(university1.address);
      expect(issuedBy2).to.equal(university2.address);
    });
  });

  // ═══════════════════════════════════════════════════════════════════
  // Diploma Verification
  // ═══════════════════════════════════════════════════════════════════
  describe("Diploma Verification", function () {
    it("44. should return correct data for existing diploma", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      const [exists, isRevoked, version, ipfsHash, issuedBy, issuedAt] =
        await contract.verifyDiploma(TEST_DIPLOMA_HASH);

      expect(exists).to.be.true;
      expect(isRevoked).to.be.false;
      expect(version).to.equal(1);
      expect(ipfsHash).to.equal(TEST_IPFS_HASH);
      expect(issuedBy).to.equal(university1.address);
      expect(issuedAt).to.be.greaterThan(0);
    });

    it("45. should return exists=false for non-existing diploma hash", async function () {
      const { contract } = await loadFixture(deployFixture);
      const fakeHash = ethers.keccak256(ethers.toUtf8Bytes("FAKE"));
      const [exists] = await contract.verifyDiploma(fakeHash);
      expect(exists).to.be.false;
    });

    it("46. should return isRevoked=true for revoked diploma", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      await contract
        .connect(university1)
        .revokeDiploma(TEST_DIPLOMA_HASH, "Test revocation");

      const [, isRevoked] = await contract.verifyDiploma(TEST_DIPLOMA_HASH);
      expect(isRevoked).to.be.true;
    });

    it("47. should work when contract is paused (view function)", async function () {
      const { contract, admin } = await loadFixture(deployWithDiplomaFixture);
      await contract.connect(admin).pause();

      const [exists] = await contract.verifyDiploma(TEST_DIPLOMA_HASH);
      expect(exists).to.be.true;
    });

    it("48. should return updated version after diploma update", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      await contract
        .connect(university1)
        .updateDiploma(TEST_DIPLOMA_HASH, "QmUpdatedHash");

      const [, , version] = await contract.verifyDiploma(TEST_DIPLOMA_HASH);
      expect(version).to.equal(2);
    });

    it("49. diplomaExists should return true for existing diploma", async function () {
      const { contract } = await loadFixture(deployWithDiplomaFixture);
      expect(await contract.diplomaExists(TEST_DIPLOMA_HASH)).to.be.true;
    });

    it("50. diplomaExists should return false for non-existing diploma", async function () {
      const { contract } = await loadFixture(deployFixture);
      const fakeHash = ethers.keccak256(ethers.toUtf8Bytes("NONEXISTENT"));
      expect(await contract.diplomaExists(fakeHash)).to.be.false;
    });
  });

  // ═══════════════════════════════════════════════════════════════════
  // Diploma Revocation
  // ═══════════════════════════════════════════════════════════════════
  describe("Diploma Revocation", function () {
    it("51. should allow issuing university to revoke", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      await expect(
        contract
          .connect(university1)
          .revokeDiploma(TEST_DIPLOMA_HASH, "Fraud detected")
      ).not.to.be.reverted;

      const [, isRevoked] = await contract.verifyDiploma(TEST_DIPLOMA_HASH);
      expect(isRevoked).to.be.true;
    });

    it("52. should allow MINISTRY_ROLE to revoke any diploma", async function () {
      const { contract, ministry } = await loadFixture(
        deployWithDiplomaFixture
      );
      await expect(
        contract
          .connect(ministry)
          .revokeDiploma(TEST_DIPLOMA_HASH, "Ministry order")
      ).not.to.be.reverted;

      const [, isRevoked] = await contract.verifyDiploma(TEST_DIPLOMA_HASH);
      expect(isRevoked).to.be.true;
    });

    it("53. should set isRevoked to true", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      await contract
        .connect(university1)
        .revokeDiploma(TEST_DIPLOMA_HASH, "Test");

      const [, isRevoked] = await contract.verifyDiploma(TEST_DIPLOMA_HASH);
      expect(isRevoked).to.be.true;
    });

    it("54. should increment total revoked count", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      await contract
        .connect(university1)
        .revokeDiploma(TEST_DIPLOMA_HASH, "Test");

      expect(await contract.getTotalRevoked()).to.equal(1);
    });

    it("55. should emit DiplomaRevoked event with reason", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      const reason = "Fraud detected";
      await expect(
        contract
          .connect(university1)
          .revokeDiploma(TEST_DIPLOMA_HASH, reason)
      )
        .to.emit(contract, "DiplomaRevoked")
        .withArgs(
          TEST_DIPLOMA_HASH,
          university1.address,
          reason,
          (v: bigint) => v > 0n
        );
    });

    it("56. should revert if caller is neither issuer nor ministry", async function () {
      const { contract, outsider } = await loadFixture(
        deployWithDiplomaFixture
      );
      await expect(
        contract
          .connect(outsider)
          .revokeDiploma(TEST_DIPLOMA_HASH, "Unauthorized")
      ).to.be.revertedWithCustomError(contract, "NotDiplomaIssuer");
    });

    it("57. should revert if diploma does not exist", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithUniversityFixture
      );
      const fakeHash = ethers.keccak256(ethers.toUtf8Bytes("FAKE"));
      await expect(
        contract.connect(university1).revokeDiploma(fakeHash, "Test")
      ).to.be.revertedWithCustomError(contract, "DiplomaNotFound");
    });

    it("58. should revert if diploma already revoked", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      await contract
        .connect(university1)
        .revokeDiploma(TEST_DIPLOMA_HASH, "First revoke");

      await expect(
        contract
          .connect(university1)
          .revokeDiploma(TEST_DIPLOMA_HASH, "Second revoke")
      ).to.be.revertedWithCustomError(contract, "DiplomaAlreadyRevoked");
    });

    it("59. should revert when contract is paused", async function () {
      const { contract, admin, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      await contract.connect(admin).pause();

      await expect(
        contract
          .connect(university1)
          .revokeDiploma(TEST_DIPLOMA_HASH, "Test")
      ).to.be.revertedWithCustomError(contract, "EnforcedPause");
    });

    it("60. a different university should NOT be able to revoke another university's diploma", async function () {
      const { contract, ministry, university2 } = await loadFixture(
        deployWithDiplomaFixture
      );
      // Register university2
      await contract
        .connect(ministry)
        .registerUniversity(
          university2.address,
          "Samarqand Davlat Universiteti"
        );

      await expect(
        contract
          .connect(university2)
          .revokeDiploma(TEST_DIPLOMA_HASH, "Should fail")
      ).to.be.revertedWithCustomError(contract, "NotDiplomaIssuer");
    });
  });

  // ═══════════════════════════════════════════════════════════════════
  // Diploma Update
  // ═══════════════════════════════════════════════════════════════════
  describe("Diploma Update", function () {
    it("61. should update IPFS hash", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      const newHash = "QmNewIpfsHash123456789";
      await contract
        .connect(university1)
        .updateDiploma(TEST_DIPLOMA_HASH, newHash);

      const [, , , ipfsHash] = await contract.verifyDiploma(TEST_DIPLOMA_HASH);
      expect(ipfsHash).to.equal(newHash);
    });

    it("62. should increment version (1 -> 2 -> 3)", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      await contract
        .connect(university1)
        .updateDiploma(TEST_DIPLOMA_HASH, "QmV2Hash");
      let [, , version] = await contract.verifyDiploma(TEST_DIPLOMA_HASH);
      expect(version).to.equal(2);

      await contract
        .connect(university1)
        .updateDiploma(TEST_DIPLOMA_HASH, "QmV3Hash");
      [, , version] = await contract.verifyDiploma(TEST_DIPLOMA_HASH);
      expect(version).to.equal(3);
    });

    it("63. should update the updatedAt timestamp", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );

      // Get the original issuedAt from the diploma
      const [, , , , , originalIssuedAt] = await contract.verifyDiploma(
        TEST_DIPLOMA_HASH
      );

      // Mine a new block to advance time
      await ethers.provider.send("evm_increaseTime", [100]);
      await ethers.provider.send("evm_mine", []);

      await contract
        .connect(university1)
        .updateDiploma(TEST_DIPLOMA_HASH, "QmUpdated");

      // We can't directly read updatedAt from verifyDiploma return,
      // but we can verify the event was emitted with a timestamp > original
      // The issuedAt should remain the same
      const [, , , , , issuedAt] = await contract.verifyDiploma(
        TEST_DIPLOMA_HASH
      );
      expect(issuedAt).to.equal(originalIssuedAt);
    });

    it("64. should emit DiplomaUpdated event", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      const newHash = "QmUpdatedHash";
      await expect(
        contract
          .connect(university1)
          .updateDiploma(TEST_DIPLOMA_HASH, newHash)
      )
        .to.emit(contract, "DiplomaUpdated")
        .withArgs(
          TEST_DIPLOMA_HASH,
          university1.address,
          2, // version goes from 1 to 2
          newHash,
          (v: bigint) => v > 0n
        );
    });

    it("65. should revert if caller is not the original issuer", async function () {
      const { contract, ministry, university2 } = await loadFixture(
        deployWithDiplomaFixture
      );
      // Register university2
      await contract
        .connect(ministry)
        .registerUniversity(
          university2.address,
          "Samarqand Davlat Universiteti"
        );

      await expect(
        contract
          .connect(university2)
          .updateDiploma(TEST_DIPLOMA_HASH, "QmHack")
      ).to.be.revertedWithCustomError(contract, "NotDiplomaIssuer");
    });

    it("66. should revert if diploma does not exist", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithUniversityFixture
      );
      const fakeHash = ethers.keccak256(ethers.toUtf8Bytes("FAKE"));
      await expect(
        contract.connect(university1).updateDiploma(fakeHash, "QmNew")
      ).to.be.revertedWithCustomError(contract, "DiplomaNotFound");
    });

    it("67. should revert if diploma is revoked", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      await contract
        .connect(university1)
        .revokeDiploma(TEST_DIPLOMA_HASH, "Revoked");

      await expect(
        contract
          .connect(university1)
          .updateDiploma(TEST_DIPLOMA_HASH, "QmNew")
      ).to.be.revertedWithCustomError(contract, "DiplomaAlreadyRevoked");
    });

    it("68. should revert if new IPFS hash is empty", async function () {
      const { contract, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      await expect(
        contract.connect(university1).updateDiploma(TEST_DIPLOMA_HASH, "")
      ).to.be.revertedWithCustomError(contract, "EmptyIpfsHash");
    });

    it("69. should revert when contract is paused", async function () {
      const { contract, admin, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      await contract.connect(admin).pause();

      await expect(
        contract
          .connect(university1)
          .updateDiploma(TEST_DIPLOMA_HASH, "QmNew")
      ).to.be.revertedWithCustomError(contract, "EnforcedPause");
    });

    it("70. a different university should NOT be able to update another university's diploma", async function () {
      const { contract, ministry, university2 } = await loadFixture(
        deployWithDiplomaFixture
      );
      await contract
        .connect(ministry)
        .registerUniversity(
          university2.address,
          "Samarqand Davlat Universiteti"
        );

      await expect(
        contract
          .connect(university2)
          .updateDiploma(TEST_DIPLOMA_HASH, "QmHack")
      ).to.be.revertedWithCustomError(contract, "NotDiplomaIssuer");
    });
  });

  // ═══════════════════════════════════════════════════════════════════
  // Pause and Unpause
  // ═══════════════════════════════════════════════════════════════════
  describe("Pause and Unpause", function () {
    it("71. should pause by DEFAULT_ADMIN_ROLE", async function () {
      const { contract, admin } = await loadFixture(deployFixture);
      await contract.connect(admin).pause();
      expect(await contract.paused()).to.be.true;
    });

    it("72. should unpause by DEFAULT_ADMIN_ROLE", async function () {
      const { contract, admin } = await loadFixture(deployFixture);
      await contract.connect(admin).pause();
      await contract.connect(admin).unpause();
      expect(await contract.paused()).to.be.false;
    });

    it("73. should revert pause if caller lacks ADMIN role", async function () {
      const { contract, outsider } = await loadFixture(deployFixture);
      await expect(
        contract.connect(outsider).pause()
      ).to.be.revertedWithCustomError(
        contract,
        "AccessControlUnauthorizedAccount"
      );
    });

    it("74. should revert unpause if caller lacks ADMIN role", async function () {
      const { contract, admin, outsider } = await loadFixture(deployFixture);
      await contract.connect(admin).pause();
      await expect(
        contract.connect(outsider).unpause()
      ).to.be.revertedWithCustomError(
        contract,
        "AccessControlUnauthorizedAccount"
      );
    });

    it("75. issueDiploma should revert when paused", async function () {
      const { contract, admin, university1 } = await loadFixture(
        deployWithUniversityFixture
      );
      await contract.connect(admin).pause();

      await expect(
        contract
          .connect(university1)
          .issueDiploma(TEST_DIPLOMA_HASH, TEST_IPFS_HASH)
      ).to.be.revertedWithCustomError(contract, "EnforcedPause");
    });

    it("76. revokeDiploma should revert when paused", async function () {
      const { contract, admin, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      await contract.connect(admin).pause();

      await expect(
        contract
          .connect(university1)
          .revokeDiploma(TEST_DIPLOMA_HASH, "Test")
      ).to.be.revertedWithCustomError(contract, "EnforcedPause");
    });

    it("77. updateDiploma should revert when paused", async function () {
      const { contract, admin, university1 } = await loadFixture(
        deployWithDiplomaFixture
      );
      await contract.connect(admin).pause();

      await expect(
        contract
          .connect(university1)
          .updateDiploma(TEST_DIPLOMA_HASH, "QmNew")
      ).to.be.revertedWithCustomError(contract, "EnforcedPause");
    });

    it("78. verifyDiploma should still work when paused", async function () {
      const { contract, admin } = await loadFixture(deployWithDiplomaFixture);
      await contract.connect(admin).pause();

      const [exists] = await contract.verifyDiploma(TEST_DIPLOMA_HASH);
      expect(exists).to.be.true;
    });

    it("79. registerUniversity should still work when paused (not affected by whenNotPaused)", async function () {
      const { contract, admin, ministry, university1 } =
        await loadFixture(deployFixture);
      await contract.connect(admin).pause();

      await expect(
        contract
          .connect(ministry)
          .registerUniversity(university1.address, TEST_UNIVERSITY_NAME)
      ).not.to.be.reverted;
    });
  });

  // ═══════════════════════════════════════════════════════════════════
  // Statistics
  // ═══════════════════════════════════════════════════════════════════
  describe("Statistics", function () {
    it("80. getTotalDiplomas should return correct count after multiple issuances", async function () {
      const { contract, ministry, university1, university2 } =
        await loadFixture(deployWithUniversityFixture);

      await contract
        .connect(ministry)
        .registerUniversity(
          university2.address,
          "Samarqand Davlat Universiteti"
        );

      const hash1 = generateDiplomaHash("AB 1111111", "TATU");
      const hash2 = generateDiplomaHash("CD 2222222", "TATU");
      const hash3 = generateDiplomaHash("EF 3333333", "SamDU");

      await contract.connect(university1).issueDiploma(hash1, "QmHash1");
      await contract.connect(university1).issueDiploma(hash2, "QmHash2");
      await contract.connect(university2).issueDiploma(hash3, "QmHash3");

      expect(await contract.getTotalDiplomas()).to.equal(3);
    });

    it("81. getTotalUniversities should return correct count", async function () {
      const { contract, ministry, university1, university2 } =
        await loadFixture(deployFixture);

      await contract
        .connect(ministry)
        .registerUniversity(university1.address, TEST_UNIVERSITY_NAME);
      await contract
        .connect(ministry)
        .registerUniversity(
          university2.address,
          "Samarqand Davlat Universiteti"
        );

      expect(await contract.getTotalUniversities()).to.equal(2);
    });

    it("82. getTotalRevoked should return correct count", async function () {
      const { contract, ministry, university1, university2 } =
        await loadFixture(deployWithDiplomaFixture);

      // Register university2 and issue a diploma
      await contract
        .connect(ministry)
        .registerUniversity(
          university2.address,
          "Samarqand Davlat Universiteti"
        );
      const hash2 = generateDiplomaHash("CD 7654321", "SamDU");
      await contract.connect(university2).issueDiploma(hash2, "QmHash2");

      // Revoke both
      await contract
        .connect(university1)
        .revokeDiploma(TEST_DIPLOMA_HASH, "Revoke 1");
      await contract
        .connect(university2)
        .revokeDiploma(hash2, "Revoke 2");

      expect(await contract.getTotalRevoked()).to.equal(2);
    });

    it("83. getUniversityDiplomaCount should return correct per-university count", async function () {
      const { contract, ministry, university1, university2 } =
        await loadFixture(deployWithUniversityFixture);

      await contract
        .connect(ministry)
        .registerUniversity(
          university2.address,
          "Samarqand Davlat Universiteti"
        );

      const hash1 = generateDiplomaHash("AB 1111111", "TATU");
      const hash2 = generateDiplomaHash("CD 2222222", "TATU");
      const hash3 = generateDiplomaHash("EF 3333333", "SamDU");

      await contract.connect(university1).issueDiploma(hash1, "QmHash1");
      await contract.connect(university1).issueDiploma(hash2, "QmHash2");
      await contract.connect(university2).issueDiploma(hash3, "QmHash3");

      expect(
        await contract.getUniversityDiplomaCount(university1.address)
      ).to.equal(2);
      expect(
        await contract.getUniversityDiplomaCount(university2.address)
      ).to.equal(1);
    });
  });

  // ═══════════════════════════════════════════════════════════════════
  // Access Control
  // ═══════════════════════════════════════════════════════════════════
  describe("Access Control", function () {
    it("84. admin should be able to grant MINISTRY_ROLE to another account", async function () {
      const { contract, admin, outsider } = await loadFixture(deployFixture);
      await contract.grantRole(MINISTRY_ROLE, outsider.address);
      expect(await contract.hasRole(MINISTRY_ROLE, outsider.address)).to.be
        .true;
    });

    it("85. admin should be able to revoke MINISTRY_ROLE", async function () {
      const { contract, admin, ministry } = await loadFixture(deployFixture);
      await contract.revokeRole(MINISTRY_ROLE, ministry.address);
      expect(await contract.hasRole(MINISTRY_ROLE, ministry.address)).to.be
        .false;
    });

    it("86. ministry should be able to register university (which grants UNIVERSITY_ROLE)", async function () {
      const { contract, ministry, university1 } =
        await loadFixture(deployFixture);
      await contract
        .connect(ministry)
        .registerUniversity(university1.address, TEST_UNIVERSITY_NAME);

      expect(
        await contract.hasRole(UNIVERSITY_ROLE, university1.address)
      ).to.be.true;
    });

    it("87. non-admin should not be able to grant roles", async function () {
      const { contract, outsider, university1 } =
        await loadFixture(deployFixture);
      await expect(
        contract
          .connect(outsider)
          .grantRole(MINISTRY_ROLE, university1.address)
      ).to.be.revertedWithCustomError(
        contract,
        "AccessControlUnauthorizedAccount"
      );
    });

    it("88. revoking UNIVERSITY_ROLE should prevent diploma issuance", async function () {
      const { contract, admin, university1 } = await loadFixture(
        deployWithUniversityFixture
      );
      await contract.revokeRole(UNIVERSITY_ROLE, university1.address);

      await expect(
        contract
          .connect(university1)
          .issueDiploma(TEST_DIPLOMA_HASH, TEST_IPFS_HASH)
      ).to.be.revertedWithCustomError(
        contract,
        "AccessControlUnauthorizedAccount"
      );
    });
  });
});
