import { ethers, upgrades } from "hardhat";
import { loadFixture } from "@nomicfoundation/hardhat-toolbox/network-helpers";

// ─── Constants ─────────────────────────────────────────────────────
export const TEST_DIPLOMA_HASH = ethers.keccak256(
  ethers.toUtf8Bytes("AB 1234567-TATU")
);
export const TEST_IPFS_HASH = "QmXoypizjW3WknFiJnKLwHCnL72vedxjQkDDP1mXWo6uco";
export const TEST_UNIVERSITY_NAME = "Toshkent Axborot Texnologiyalari Universiteti";
export const MINISTRY_ROLE = ethers.keccak256(ethers.toUtf8Bytes("MINISTRY_ROLE"));
export const UNIVERSITY_ROLE = ethers.keccak256(
  ethers.toUtf8Bytes("UNIVERSITY_ROLE")
);
export const DEFAULT_ADMIN_ROLE = ethers.ZeroHash;

// ─── Helpers ───────────────────────────────────────────────────────

export function generateDiplomaHash(
  diplomaNumber: string,
  universityCode: string
): string {
  return ethers.keccak256(
    ethers.toUtf8Bytes(`${diplomaNumber}-${universityCode}`)
  );
}

// ─── Fixtures ──────────────────────────────────────────────────────

export async function deployFixture() {
  const [admin, ministry, university1, university2, outsider] =
    await ethers.getSigners();

  const DiplomaRegistry = await ethers.getContractFactory("DiplomaRegistry");
  const contract = await upgrades.deployProxy(
    DiplomaRegistry,
    [admin.address],
    {
      initializer: "initialize",
      kind: "uups",
    }
  );
  await contract.waitForDeployment();

  // Grant ministry role to the ministry account
  await contract.grantRole(MINISTRY_ROLE, ministry.address);

  return { contract, admin, ministry, university1, university2, outsider };
}

export async function deployWithUniversityFixture() {
  const { contract, admin, ministry, university1, university2, outsider } =
    await loadFixture(deployFixture);

  // Register university1
  await contract
    .connect(ministry)
    .registerUniversity(university1.address, TEST_UNIVERSITY_NAME);

  return { contract, admin, ministry, university1, university2, outsider };
}

export async function deployWithDiplomaFixture() {
  const { contract, admin, ministry, university1, university2, outsider } =
    await loadFixture(deployWithUniversityFixture);

  // Issue a test diploma
  await contract
    .connect(university1)
    .issueDiploma(TEST_DIPLOMA_HASH, TEST_IPFS_HASH);

  return { contract, admin, ministry, university1, university2, outsider };
}
