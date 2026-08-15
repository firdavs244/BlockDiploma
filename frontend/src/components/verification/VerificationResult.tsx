import { Spinner } from "../ui/Spinner";
import { useVerificationStore } from "../../store/verification";
import { ResultSuccess } from "./ResultSuccess";
import { ResultRevoked } from "./ResultRevoked";
import { ResultNotFound } from "./ResultNotFound";
import { useTranslation } from "../../i18n";

export function VerificationResult() {
  const { t } = useTranslation();
  const { result, isLoading } = useVerificationStore();

  if (isLoading) {
    return (
      <div className="flex flex-col items-center justify-center py-16">
        <Spinner size="lg" />
        <p className="mt-4 text-sm text-gray-500">{t("verify.loading")}</p>
      </div>
    );
  }

  if (!result) return null;

  if (!result.found) {
    return <ResultNotFound />;
  }

  if (result.is_revoked) {
    return <ResultRevoked diploma={result.diploma!} blockchain={result.blockchain} verifiedAt={result.verified_at} />;
  }

  return <ResultSuccess diploma={result.diploma!} blockchain={result.blockchain} verifiedAt={result.verified_at} />;
}
