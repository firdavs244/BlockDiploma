import { AlertTriangle } from "lucide-react";
import { Alert } from "../ui/Alert";
import { useTranslation } from "../../i18n";

export function ResultNotFound() {
  const { t } = useTranslation();

  return (
    <div className="animate-fade-in-up space-y-6">
      <div className="rounded-xl border border-gray-200 bg-gray-50 p-6">
        <div className="flex items-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-full bg-gray-300">
            <AlertTriangle className="h-6 w-6 text-gray-600" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-gray-800">{t("result.not_found")}</h3>
            <p className="text-sm text-gray-600">
              {t("result.not_found_text")}
            </p>
          </div>
        </div>
      </div>

      <Alert variant="info" title={t("result.what_to_do")}>
        <ul className="mt-1 list-inside list-disc space-y-1">
          <li>{t("result.tip1")}</li>
          <li>{t("result.tip2")}</li>
          <li>{t("result.tip3")}</li>
          <li>{t("result.tip4")}</li>
        </ul>
      </Alert>
    </div>
  );
}
