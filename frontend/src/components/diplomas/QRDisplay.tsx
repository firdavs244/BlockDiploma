import { Copy, Download, QrCode } from "lucide-react";
import { useState } from "react";
import { Button } from "../ui/Button";
import type { QRData } from "../../types";

interface QRDisplayProps {
  qrData: QRData;
}

export function QRDisplay({ qrData }: QRDisplayProps) {
  const [copied, setCopied] = useState(false);

  const qrImageUrl = `https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=${encodeURIComponent(qrData.verification_url)}`;

  const copyUrl = async () => {
    await navigator.clipboard.writeText(qrData.verification_url);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const downloadQR = () => {
    const link = document.createElement("a");
    link.href = qrImageUrl;
    link.download = `diploma-${qrData.diploma_number}-qr.png`;
    link.click();
  };

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-6 text-center">
      <h3 className="mb-4 flex items-center justify-center gap-2 text-lg font-semibold">
        <QrCode className="h-5 w-5" />
        QR kod
      </h3>
      <img
        src={qrImageUrl}
        alt="QR Code"
        width={200}
        height={200}
        className="mx-auto rounded-lg border"
      />
      <p className="mt-3 font-mono text-sm text-gray-600">{qrData.diploma_number}</p>
      <p className="mt-1 max-w-[200px] mx-auto truncate text-xs text-gray-400" title={qrData.verification_url}>
        {qrData.verification_url}
      </p>
      <div className="mt-4 flex justify-center gap-2">
        <Button variant="outline" size="sm" onClick={copyUrl}>
          <Copy className="mr-1 h-3.5 w-3.5" />
          {copied ? "Nusxalandi" : "Havola nusxalash"}
        </Button>
        <Button variant="outline" size="sm" onClick={downloadQR}>
          <Download className="mr-1 h-3.5 w-3.5" />
          Yuklab olish
        </Button>
      </div>
    </div>
  );
}
