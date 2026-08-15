import { useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { Shield } from "lucide-react";
import { Card, CardBody } from "../components/ui/Card";
import { Container } from "../components/ui/Container";
import { LoginForm } from "../components/auth/LoginForm";
import { useAuthStore } from "../store/auth";
import { useDocumentTitle } from "../hooks/useDocumentTitle";
import { useTranslation } from "../i18n";

export default function LoginPage() {
  const { t } = useTranslation();
  useDocumentTitle(`${t("login.title")} — BlockDiploma`);
  const navigate = useNavigate();
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);

  useEffect(() => {
    if (isAuthenticated) {
      navigate("/dashboard", { replace: true });
    }
  }, [isAuthenticated, navigate]);

  return (
    <div className="flex min-h-[70vh] items-center bg-gray-50 py-12">
      <Container size="sm">
        <div className="mx-auto max-w-md">
          <div className="text-center">
            <Shield className="mx-auto h-12 w-12 text-primary-700" />
            <h1 className="mt-4 text-2xl font-bold text-gray-900">{t("login.title")}</h1>
            <p className="mt-2 text-gray-600">
              {t("login.subtitle")}
            </p>
          </div>

          <Card className="mt-8">
            <CardBody className="p-6 sm:p-8">
              <LoginForm />
            </CardBody>
          </Card>

          <p className="mt-6 text-center text-sm text-gray-500">
            {t("login.footer")}
          </p>
        </div>
      </Container>
    </div>
  );
}
