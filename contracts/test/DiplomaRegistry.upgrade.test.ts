import { expect } from "chai";
import { ethers, upgrades } from "hardhat";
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

describe("DiplomaRegistry Upgrade", function () {
  it("89. should upgrade to V2 by admin", async function () {
    const { contract, admin } = await loadFixture(deployFixture);

    const DiplomaRegistryV2 =
      await ethers.getContractFactory("DiplomaRegistryV2");
    const upgraded = await upgrades.upgradeProxy(
      await contract.getAddress(),
      DiplomaRegistryV2,
      { call: { fn: "initializeV2" } }
    );
    await upgraded.waitForDeployment();

    expect(await upgraded.getContractVersion()).to.equal("2.0.0");
  });

  it("90. should revert upgrade by non-admin", async function () {
    const { contract, outsider } = await loadFixture(deployFixture);

    const DiplomaRegistryV2 = await ethers.getContractFactory(
      "DiplomaRegistryV2",
      outsider
    );

    await expect(
      upgrades.upgradeProxy(
        await contract.getAddress(),
        DiplomaRegistryV2
      )
    ).to.be.revertedWithCustomError(
      contract,
      "AccessControlUnauthorizedAccount"
    );
  });

  it("91. should preserve all diploma data after upgrade", async function () {
    const { contract, admin, university1 } = await loadFixture(
      deployWithDiplomaFixture
    );

    const DiplomaRegistryV2 =
      await ethers.getContractFactory("DiplomaRegistryV2");
    const upgraded = await upgrades.upgradeProxy(
      await contract.getAddress(),
      DiplomaRegistryV2,
      { call: { fn: "initializeV2" } }
    );

    const [exists, isRevoked, version, ipfsHash, issuedBy, issuedAt] =
      await upgraded.verifyDiploma(TEST_DIPLOMA_HASH);

    expect(exists).to.be.true;
    expect(isRevoked).to.be.false;
    expect(version).to.equal(1);
    expect(ipfsHash).to.equal(TEST_IPFS_HASH);
    expect(issuedBy).to.equal(university1.address);
    expect(issuedAt).to.be.greaterThan(0);
  });

  it("92. should preserve all university data after upgrade", async function () {
    const { contract, university1 } = await loadFixture(
      deployWithUniversityFixture
    );

    const DiplomaRegistryV2 =
      await ethers.getContractFactory("DiplomaRegistryV2");
    const upgraded = await upgrades.upgradeProxy(
      await contract.getAddress(),
      DiplomaRegistryV2,
      { call: { fn: "initializeV2" } }
    );

    const uni = await upgraded.getUniversity(university1.address);
    expect(uni.isRegistered).to.be.true;
    expect(uni.isActive).to.be.true;
    expect(uni.name).to.equal(TEST_UNIVERSITY_NAME);
  });

  it("93. should preserve total counts after upgrade", async function () {
    const { contract, university1 } = await loadFixture(
      deployWithDiplomaFixture
    );

    // Revoke the diploma to get a revoked count
    await contract
      .connect(university1)
      .revokeDiploma(TEST_DIPLOMA_HASH, "Pre-upgrade revoke");

    const totalDiplomasBefore = await contract.getTotalDiplomas();
    const totalUniversitiesBefore = await contract.getTotalUniversities();
    const totalRevokedBefore = await contract.getTotalRevoked();

    const DiplomaRegistryV2 =
      await ethers.getContractFactory("DiplomaRegistryV2");
    const upgraded = await upgrades.upgradeProxy(
      await contract.getAddress(),
      DiplomaRegistryV2,
      { call: { fn: "initializeV2" } }
    );

    expect(await upgraded.getTotalDiplomas()).to.equal(totalDiplomasBefore);
    expect(await upgraded.getTotalUniversities()).to.equal(
      totalUniversitiesBefore
    );
    expect(await upgraded.getTotalRevoked()).to.equal(totalRevokedBefore);
  });

  it("94. V2 new function (getContractVersion) should work after upgrade", async function () {
    const { contract } = await loadFixture(deployFixture);

    const DiplomaRegistryV2 =
      await ethers.getContractFactory("DiplomaRegistryV2");
    const upgraded = await upgrades.upgradeProxy(
      await contract.getAddress(),
      DiplomaRegistryV2,
      { call: { fn: "initializeV2" } }
    );

    expect(await upgraded.getContractVersion()).to.equal("2.0.0");
  });

  it("95. V2 reinitializer should set version string", async function () {
    const { contract } = await loadFixture(deployFixture);

    const DiplomaRegistryV2 =
      await ethers.getContractFactory("DiplomaRegistryV2");
    const upgraded = await upgrades.upgradeProxy(
      await contract.getAddress(),
      DiplomaRegistryV2,
      { call: { fn: "initializeV2" } }
    );

    expect(await upgraded.getContractVersion()).to.equal("2.0.0");

    // setVersion should also work
    await upgraded.setVersion("2.1.0");
    expect(await upgraded.getContractVersion()).to.equal("2.1.0");
  });

  it("96. existing functions should still work after upgrade", async function () {
    const { contract, ministry, university1, university2 } =
      await loadFixture(deployWithUniversityFixture);

    const DiplomaRegistryV2 =
      await ethers.getContractFactory("DiplomaRegistryV2");
    const upgraded = await upgrades.upgradeProxy(
      await contract.getAddress(),
      DiplomaRegistryV2,
      { call: { fn: "initializeV2" } }
    );

    // registerUniversity should still work
    await upgraded
      .connect(ministry)
      .registerUniversity(
        university2.address,
        "Samarqand Davlat Universiteti"
      );

    expect(await upgraded.getTotalUniversities()).to.equal(2);
  });

  it("97. should be able to issue new diplomas after upgrade", async function () {
    const { contract, university1 } = await loadFixture(
      deployWithUniversityFixture
    );

    const DiplomaRegistryV2 =
      await ethers.getContractFactory("DiplomaRegistryV2");
    const upgraded = await upgrades.upgradeProxy(
      await contract.getAddress(),
      DiplomaRegistryV2,
      { call: { fn: "initializeV2" } }
    );

    await upgraded
      .connect(university1)
      .issueDiploma(TEST_DIPLOMA_HASH, TEST_IPFS_HASH);

    const [exists] = await upgraded.verifyDiploma(TEST_DIPLOMA_HASH);
    expect(exists).to.be.true;
  });

  it("98. should be able to verify old diplomas after upgrade", async function () {
    const { contract, university1 } = await loadFixture(
      deployWithDiplomaFixture
    );

    const DiplomaRegistryV2 =
      await ethers.getContractFactory("DiplomaRegistryV2");
    const upgraded = await upgrades.upgradeProxy(
      await contract.getAddress(),
      DiplomaRegistryV2,
      { call: { fn: "initializeV2" } }
    );

    const [exists, isRevoked, version, ipfsHash, issuedBy] =
      await upgraded.verifyDiploma(TEST_DIPLOMA_HASH);

    expect(exists).to.be.true;
    expect(isRevoked).to.be.false;
    expect(version).to.equal(1);
    expect(ipfsHash).to.equal(TEST_IPFS_HASH);
    expect(issuedBy).to.equal(university1.address);
  });
});
