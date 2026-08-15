import { useState } from "react";
import { ExternalLink, Copy, Check, Link2, FileDigit, Layers } from "lucide-react";
import { Card, CardBody, CardHeader } from "../ui/Card";
import { truncateHash } from "../../utils/format";
import type { BlockchainInfo } from "../../types";

interface BlockchainProofProps {
  blockchain: BlockchainInfo;
}

export function BlockchainProof({ blockchain }: BlockchainProofProps) {
  const [copied, setCopied] = useState<string | null>(null);

  const handleCopy = async (text: string, field: string) => {
    await navigator.clipboard.writeText(text);
    setCopied(field);
    setTimeout(() => setCopied(null), 2000);
  };

  const explorerUrl = blockchain.tx_hash
    ? `https://polygonscan.com/tx/${blockchain.tx_hash}`
    : null;

  return (
    <Card>
      <CardHeader>
        <h4 className="flex items-center gap-2 text-base font-semibold text-gray-900">
          <Link2 className="h-5 w-5 text-primary-700" />
          Blockchain tasdiqlash
        </h4>
      </CardHeader>
      <CardBody className="space-y-4">
        {blockchain.tx_hash && (
          <ProofRow
            icon={FileDigit}
            label="Transaction Hash"
            value={blockchain.tx_hash}
            displayValue={truncateHash(blockchain.tx_hash)}
            onCopy={() => handleCopy(blockchain.tx_hash!, "tx")}
            copied={copied === "tx"}
          />
        )}

        {blockchain.ipfs_hash && (
          <ProofRow
            icon={Link2}
            label="IPFS Hash"
            value={blockchain.ipfs_hash}
            displayValue={truncateHash(blockchain.ipfs_hash)}
            onCopy={() => handleCopy(blockchain.ipfs_hash!, "ipfs")}
            copied={copied === "ipfs"}
          />
        )}

        {blockchain.version !== null && (
          <div className="flex items-center gap-3">
            <Layers className="h-4 w-4 text-gray-400" />
            <div>
              <div className="text-xs text-gray-500">Versiya</div>
              <div className="text-sm font-medium text-gray-900">v{blockchain.version}</div>
            </div>
          </div>
        )}

        {explorerUrl && (
          <a
            href={explorerUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 rounded-lg border border-primary-200 bg-primary-50 px-4 py-2 text-sm font-medium text-primary-700 transition-colors hover:bg-primary-100"
          >
            <ExternalLink className="h-4 w-4" />
            Polygon Explorer'da ko'rish
          </a>
        )}
      </CardBody>
    </Card>
  );
}

interface ProofRowProps {
  icon: typeof FileDigit;
  label: string;
  value: string;
  displayValue: string;
  onCopy: () => void;
  copied: boolean;
}

function ProofRow({ icon: Icon, label, displayValue, onCopy, copied }: ProofRowProps) {
  return (
    <div className="flex items-center gap-3">
      <Icon className="h-4 w-4 text-gray-400" />
      <div className="min-w-0 flex-1">
        <div className="text-xs text-gray-500">{label}</div>
        <div className="font-mono-hash text-sm font-medium text-gray-900">{displayValue}</div>
      </div>
      <button
        onClick={onCopy}
        className="rounded p-1.5 text-gray-400 transition-colors hover:bg-gray-100 hover:text-gray-600"
        title="Nusxa olish"
      >
        {copied ? <Check className="h-4 w-4 text-green-500" /> : <Copy className="h-4 w-4" />}
      </button>
    </div>
  );
}
