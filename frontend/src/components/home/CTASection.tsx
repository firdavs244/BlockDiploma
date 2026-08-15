import { ArrowRight } from "lucide-react";
import { Link } from "react-router-dom";
import { Container } from "../ui/Container";
import { useTranslation } from "../../i18n";

export function CTASection() {
  const { t } = useTranslation();

  return (
    <section className="bg-gradient-to-br from-primary-700 via-primary-800 to-primary-900 py-16 md:py-24">
      <Container size="md">
        <div className="text-center">
          <h2 className="text-3xl font-bold text-white sm:text-4xl">
            {t("cta.title")}
          </h2>
          <p className="mx-auto mt-4 max-w-lg text-lg text-primary-200">
            {t("cta.text")}
          </p>
          <Link
            to="/verify"
            className="mt-8 inline-flex items-center gap-2 rounded-lg bg-white px-8 py-3.5 text-base font-semibold text-primary-700 shadow-lg transition-all hover:bg-primary-50 hover:shadow-xl"
          >
            {t("cta.button")}
            <ArrowRight className="h-5 w-5" />
          </Link>
        </div>
      </Container>
    </section>
  );
}
