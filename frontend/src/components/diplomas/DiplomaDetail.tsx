import { Edit, XCircle, Download } from "lucide-react";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { StatusBadge } from "../ui/StatusBadge";
import { Badge } from "../ui/Badge";
import { Button } from "../ui/Button";
import { useAuthStore } from "../../store/auth";
import { formatDate, degreeLabel, educationFormLabel, truncateHash } from "../../utils/format";
import { downloadCertificate } from "../../api/diplomas";
import type { Diploma, DiplomaVersion, QRData } from "../../types";
import { QRDisplay } from "./QRDisplay";

interface DiplomaDetailProps {
  diploma: Diploma;
  qrData: QRData | null;
  history: DiplomaVersion[];
  onRevoke?: () => void;
}

export function DiplomaDetail({ diploma, qrData, history, onRevoke }: DiplomaDetailProps) {
  const navigate = useNavigate();
  const user = useAuthStore((s) => s.user);
  const [downloading, setDownloading] = useState(false);

  const canEdit =
    diploma.status === "ACTIVE" &&
    (user?.role === "UNIVERSITY_ADMIN" || user?.role === "UNIVERSITY_OPERATOR") &&
    user?.university_id === diploma.university_id;
  const canRevoke =
    diploma.status === "ACTIVE" &&
    (user?.role === "SUPER_ADMIN" ||
      user?.role === "MINISTRY" ||
      user?.role === "UNIVERSITY_ADMIN");

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-3">
          <StatusBadge status={diploma.status} />
          <h2 className="font-mono text-xl font-bold">{diploma.diploma_number}</h2>
        </div>
        <div className="flex gap-2">
          <Button
            variant="outline"
            size="sm"
            loading={downloading}
            onClick={async () => {
              setDownloading(true);
              try {
                await downloadCertificate(diploma.id);
              } finally {
                setDownloading(false);
              }
            }}
          >
            <Download className="mr-1 h-4 w-4" /> Sertifikat
          </Button>
          {canEdit && (
            <Button
              variant="outline"
              size="sm"
              onClick={() => navigate(`/dashboard/diplomas/create?edit=${diploma.id}`)}
            >
              <Edit className="mr-1 h-4 w-4" /> Tahrirlash
            </Button>
          )}
          {canRevoke && (
            <Button variant="danger" size="sm" onClick={onRevoke}>
              <XCircle className="mr-1 h-4 w-4" /> Bekor qilish
            </Button>
          )}
        </div>
      </div>

      {/* Body */}
      <div className="grid gap-6 lg:grid-cols-2">
        {/* Left: Diploma info */}
        <div className="rounded-xl border border-gray-200 bg-white p-6">
          <h3 className="mb-4 text-lg font-semibold">Diplom ma'lumotlari</h3>
          <dl className="space-y-3">
            <InfoRow label="Talaba" value={diploma.student_full_name} />
            {diploma.student_full_name_en && <InfoRow label="Ism (EN)" value={diploma.student_full_name_en} />}
            <InfoRow label="Daraja" value={degreeLabel(diploma.degree)} />
            <InfoRow label="Ta'lim shakli" value={educationFormLabel(diploma.education_form)} />
            {diploma.faculty && <InfoRow label="Fakultet" value={diploma.faculty} />}
            {diploma.specialization_name && <InfoRow label="Yo'nalish" value={diploma.specialization_name} />}
            <InfoRow label="Bitirgan yili" value={String(diploma.graduation_year)} />
            {diploma.gpa !== null && <InfoRow label="GPA" value={String(diploma.gpa)} />}
          </dl>
        </div>

        {/* Right: Blockchain & QR */}
        <div className="space-y-6">
          <div className="rounded-xl border border-gray-200 bg-white p-6">
            <h3 className="mb-4 text-lg font-semibold">Blockchain ma'lumotlari</h3>
            <dl className="space-y-3">
              <InfoRow label="Hash" value={truncateHash(diploma.blockchain_diploma_hash)} mono />
              <InfoRow label="TX Hash" value={truncateHash(diploma.blockchain_tx_hash)} mono />
              <InfoRow label="IPFS" value={truncateHash(diploma.ipfs_hash)} mono />
            </dl>
          </div>
          {qrData && <QRDisplay qrData={qrData} />}
        </div>
      </div>

      {/* History */}
      {history.length > 0 && (
        <div className="rounded-xl border border-gray-200 bg-white p-6">
          <h3 className="mb-4 text-lg font-semibold">Tarix</h3>
          <div className="space-y-4">
            {history.map((v) => (
              <div key={v.id} className="flex gap-3 border-l-2 border-primary-200 pl-4">
                <div>
                  <p className="text-sm font-medium">
                    <Badge variant="neutral">v{v.version_number}</Badge>{" "}
                    {v.change_reason}
                  </p>
                  <p className="mt-1 text-xs text-gray-500">
                    {formatDate(v.created_at ?? "")}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function InfoRow({ label, value, mono }: { label: string; value: string; mono?: boolean }) {
  return (
    <div className="flex justify-between gap-2">
      <dt className="text-sm text-gray-500">{label}</dt>
      <dd className={`text-sm font-medium text-gray-900 ${mono ? "font-mono" : ""}`}>{value}</dd>
    </div>
  );
}
