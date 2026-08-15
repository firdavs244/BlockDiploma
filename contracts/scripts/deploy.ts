import { ethers, upgrades } from "hardhat";
import { saveDeployment, getNetworkName } from "./helpers";

// Standard Hardhat development account private keys (public knowledge, NEVER use in production)
const HARDHAT_ACCOUNTS = [
  "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80",
  "0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d",
  "0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a",
];

async function main() {
  console.log("=".repeat(60));
  console.log("BlockDiploma — DiplomaRegistry Deployment");
  console.log("=".repeat(60));

  const signers = await ethers.getSigners();
  const admin = signers[0];
  const ministry = signers[1];
  const university = signers[2];

  const networkName = await getNetworkName();
  const network = await ethers.provider.getNetwork();

  console.log(`\nNetwork: ${networkName} (chainId: ${network.chainId})`);
  console.log(`Deployer: ${admin.address}`);

  // 1. Deploy DiplomaRegistry as UUPS proxy
  console.log("\n[1/5] Deploying DiplomaRegistry proxy...");
  const DiplomaRegistry = await ethers.getContractFactory("DiplomaRegistry");
  const proxy = await upgrades.deployProxy(
    DiplomaRegistry,
    [admin.address],
    {
      initializer: "initialize",
      kind: "uups",
    }
  );
  await proxy.waitForDeployment();

  const proxyAddress = await proxy.getAddress();
  const implementationAddress = await upgrades.erc1967.getImplementationAddress(
    proxyAddress
  );
  console.log(`  Proxy address:          ${proxyAddress}`);
  console.log(`  Implementation address:  ${implementationAddress}`);

  // 2. Grant MINISTRY_ROLE to ministry account
  console.log("\n[2/5] Granting MINISTRY_ROLE...");
  const MINISTRY_ROLE = ethers.keccak256(ethers.toUtf8Bytes("MINISTRY_ROLE"));
  const grantTx = await proxy.grantRole(MINISTRY_ROLE, ministry.address);
  await grantTx.wait();
  console.log(`  Ministry account: ${ministry.address}`);

  // 3. Register a test university
  console.log("\n[3/5] Registering test university...");
  const universityName = "Buxoro Davlat Universiteti";
  const registerTx = await proxy
    .connect(ministry)
    .registerUniversity(university.address, universityName);
  await registerTx.wait();
  console.log(`  University wallet: ${university.address}`);
  console.log(`  University name:   ${universityName}`);

  // 4. Get ABI from compiled artifacts
  console.log("\n[4/5] Extracting ABI...");
  const artifact = await import(
    "../artifacts/contracts/DiplomaRegistry.sol/DiplomaRegistry.json"
  );
  const abi = artifact.abi;
  console.log(`  ABI entries: ${abi.length}`);

  // 5. Save deployment info
  console.log("\n[5/5] Saving deployment info...");
  const deploymentData = {
    network: networkName,
    chainId: Number(network.chainId),
    deployedAt: new Date().toISOString(),
    deployer: admin.address,
    contracts: {
      DiplomaRegistry: {
        proxy: proxyAddress,
        implementation: implementationAddress,
        abi: abi,
      },
    },
    roles: {
      admin: admin.address,
      ministry: ministry.address,
      testUniversity: {
        wallet: university.address,
        name: universityName,
      },
    },
    accounts: {
      description: "Hardhat default accounts with 10000 ETH each",
      admin: {
        address: admin.address,
        privateKey: HARDHAT_ACCOUNTS[0],
      },
      ministry: {
        address: ministry.address,
        privateKey: HARDHAT_ACCOUNTS[1],
      },
      university: {
        address: university.address,
        privateKey: HARDHAT_ACCOUNTS[2],
      },
    },
  };

  await saveDeployment(deploymentData, `${networkName}.json`);

  // Print summary
  console.log("\n" + "=".repeat(60));
  console.log("Deployment Summary");
  console.log("=".repeat(60));
  console.log(`Network:        ${networkName}`);
  console.log(`Chain ID:       ${network.chainId}`);
  console.log(`Proxy:          ${proxyAddress}`);
  console.log(`Implementation: ${implementationAddress}`);
  console.log(`Admin:          ${admin.address}`);
  console.log(`Ministry:       ${ministry.address}`);
  console.log(`University:     ${university.address} (${universityName})`);
  console.log(`Saved to:       deployments/${networkName}.json`);
  console.log("=".repeat(60));
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
