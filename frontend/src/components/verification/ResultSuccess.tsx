import { CheckCircle2, GraduationCap, BookOpen } from "lucide-react";
import { Badge } from "../ui/Badge";
import { Card, CardBody } from "../ui/Card";
import { BlockchainProof } from "./BlockchainProof";
import { formatDate, formatDateTime, degreeLabel, educationFormLabel } from "../../utils/format";
import { useTranslation } from "../../i18n";
import type { Diploma, BlockchainInfo } from "../../types";

interface ResultSuccessProps {
  diploma: Diploma;
  blockchain: BlockchainInfo | null;
  verifiedAt: string;
}

export function ResultSuccess({ diploma, blockchain, verifiedAt }: ResultSuccessProps) {
  const { t } = useTranslation();

  return (
    <div className="animate-fade-in-up space-y-6">
      <div className="rounded-xl border border-green-200 bg-green-50 p-6">
        <div className="flex items-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-full bg-green-500">
            <CheckCircle2 className="h-6 w-6 text-white" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-green-800">{t("result.verified")}</h3>
            <p className="text-sm text-green-700">
              {t("result.verified_at")}: {formatDateTime(verifiedAt)}
            </p>
          </div>
          <Badge variant="success" className="ml-auto">{t("result.active")}</Badge>
        </div>
      </div>

      <Card>
        <CardBody className="space-y-6">
          <div>
            <h4 className="flex items-center gap-2 text-base font-semibold text-gray-900">
              <GraduationCap className="h-5 w-5 text-primary-700" />
              {t("result.diploma_info")}
            </h4>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <InfoRow label={t("result.diploma_number")} value={diploma.diploma_number} />
            <InfoRow label={t("result.student")} value={diploma.student_full_name} />
            <InfoRow label={t("result.faculty")} value={diploma.faculty ?? "—"} />
            <InfoRow label={t("result.speciality")} value={diploma.specialization_name ?? "—"} />
          </div>

          <div className="border-t border-gray-100 pt-4">
            <h4 className="flex items-center gap-2 text-base font-semibold text-gray-900">
              <BookOpen className="h-5 w-5 text-primary-700" />
              {t("result.education_info")}
            </h4>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <InfoRow label={t("result.degree")} value={degreeLabel(diploma.degree)} />
            <InfoRow label={t("result.education_form")} value={educationFormLabel(diploma.education_form)} />
            <InfoRow label={t("result.graduation_year")} value={diploma.graduation_year.toString()} />
            {diploma.gpa !== null && <InfoRow label={t("result.gpa")} value={String(diploma.gpa)} />}
          </div>

          {blockchain && <BlockchainProof blockchain={blockchain} />}
        </CardBody>
      </Card>
    </div>
  );
}

function InfoRow({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt className="text-sm text-gray-500">{label}</dt>
      <dd className="mt-0.5 font-medium text-gray-900">{value}</dd>
    </div>
  );
}
