import * as fs from "fs";
import * as path from "path";
import { ethers } from "hardhat";

/**
 * Saves deployment data as JSON to the deployments directory.
 */
export async function saveDeployment(
  data: Record<string, unknown>,
  filename: string
): Promise<void> {
  const deploymentsDir = path.join(__dirname, "..", "deployments");
  if (!fs.existsSync(deploymentsDir)) {
    fs.mkdirSync(deploymentsDir, { recursive: true });
  }
  const filePath = path.join(deploymentsDir, filename);
  fs.writeFileSync(filePath, JSON.stringify(data, null, 2));
  console.log(`Deployment saved to ${filePath}`);
}

/**
 * Returns the current network name.
 */
export async function getNetworkName(): Promise<string> {
  const network = await ethers.provider.getNetwork();
  if (network.chainId === 31337n) return "localhost";
  return network.name;
}

/**
 * Waits for a specified number of transaction confirmations.
 */
export async function waitForConfirmations(
  tx: { wait: (confirmations?: number) => Promise<unknown> },
  count: number = 1
): Promise<void> {
  await tx.wait(count);
}
