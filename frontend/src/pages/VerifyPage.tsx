import { useEffect } from "react";
import { useSearchParams } from "react-router-dom";
import { ShieldCheck } from "lucide-react";
import { Card, CardBody } from "../components/ui/Card";
import { Container } from "../components/ui/Container";
import { SearchForm } from "../components/verification/SearchForm";
import { VerificationResult } from "../components/verification/VerificationResult";
import { useVerificationStore } from "../store/verification";
import { useDocumentTitle } from "../hooks/useDocumentTitle";
import { isValidDiplomaNumber } from "../utils/validation";
import { useTranslation } from "../i18n";

export default function VerifyPage() {
  const { t } = useTranslation();
  useDocumentTitle(`${t("verify.title")} — BlockDiploma`);
  const [searchParams] = useSearchParams();
  const { verifyByNumber, clearResult } = useVerificationStore();

  useEffect(() => {
    const number = searchParams.get("number");
    const code = searchParams.get("code");
    if (number && code && isValidDiplomaNumber(number)) {
      verifyByNumber(number, code);
    }
    return () => clearResult();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div className="bg-gray-50 py-12 sm:py-16">
      <Container size="md">
        <div className="text-center">
          <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-xl bg-primary-50">
            <ShieldCheck className="h-7 w-7 text-primary-700" />
          </div>
          <h1 className="mt-4 text-3xl font-bold text-gray-900 sm:text-4xl">
            {t("verify.title")}
          </h1>
          <p className="mt-3 text-lg text-gray-600">
            {t("verify.subtitle")}
          </p>
        </div>

        <Card className="mt-8">
          <CardBody className="p-6 sm:p-8">
            <SearchForm />
          </CardBody>
        </Card>

        <div className="mt-8">
          <VerificationResult />
        </div>
      </Container>
    </div>
  );
}
