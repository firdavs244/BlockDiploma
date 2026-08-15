import { XCircle, GraduationCap, AlertTriangle } from "lucide-react";
import { Badge } from "../ui/Badge";
import { Card, CardBody } from "../ui/Card";
import { Alert } from "../ui/Alert";
import { BlockchainProof } from "./BlockchainProof";
import { formatDateTime, degreeLabel, educationFormLabel } from "../../utils/format";
import { useTranslation } from "../../i18n";
import type { Diploma, BlockchainInfo } from "../../types";

interface ResultRevokedProps {
  diploma: Diploma;
  blockchain: BlockchainInfo | null;
  verifiedAt: string;
}

export function ResultRevoked({ diploma, blockchain, verifiedAt }: ResultRevokedProps) {
  const { t } = useTranslation();

  return (
    <div className="animate-fade-in-up space-y-6">
      <div className="rounded-xl border border-red-200 bg-red-50 p-6">
        <div className="flex items-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-full bg-red-500">
            <XCircle className="h-6 w-6 text-white" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-red-800">{t("result.revoked")}</h3>
            <p className="text-sm text-red-700">
              {t("result.verified_at")}: {formatDateTime(verifiedAt)}
            </p>
          </div>
          <Badge variant="error" className="ml-auto">{t("result.revoked_badge")}</Badge>
        </div>
      </div>

      <Alert variant="warning" title="Diqqat">
        {t("result.revoked_warning")}
      </Alert>

      <Card className="opacity-75">
        <CardBody className="space-y-6">
          <div>
            <h4 className="flex items-center gap-2 text-base font-semibold text-gray-500">
              <GraduationCap className="h-5 w-5" />
              {t("result.diploma_info")}
            </h4>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <InfoRow label={t("result.diploma_number")} value={diploma.diploma_number} />
            <InfoRow label={t("result.student")} value={diploma.student_full_name} />
            <InfoRow label={t("result.degree")} value={degreeLabel(diploma.degree)} />
            <InfoRow label={t("result.education_form")} value={educationFormLabel(diploma.education_form)} />
            <InfoRow label={t("result.graduation_year")} value={diploma.graduation_year.toString()} />
          </div>

          <div className="flex items-center gap-2 border-t border-gray-100 pt-4 text-amber-600">
            <AlertTriangle className="h-5 w-5" />
            <span className="text-sm font-medium">{t("result.revoked_note")}</span>
          </div>
        </CardBody>
      </Card>

      {blockchain && <BlockchainProof blockchain={blockchain} />}
    </div>
  );
}

function InfoRow({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt className="text-sm text-gray-400">{label}</dt>
      <dd className="mt-0.5 font-medium text-gray-600 line-through">{value}</dd>
    </div>
  );
}
