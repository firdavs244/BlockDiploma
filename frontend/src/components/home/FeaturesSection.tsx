import { ShieldCheck, Zap, BadgeDollarSign } from "lucide-react";
import { Container } from "../ui/Container";
import { useTranslation } from "../../i18n";

export function FeaturesSection() {
  const { t } = useTranslation();

  const features = [
    {
      Icon: ShieldCheck,
      title: t("features.security.title"),
      text: t("features.security.text"),
    },
    {
      Icon: Zap,
      title: t("features.speed.title"),
      text: t("features.speed.text"),
    },
    {
      Icon: BadgeDollarSign,
      title: t("features.free.title"),
      text: t("features.free.text"),
    },
  ];

  return (
    <section className="py-16 md:py-24">
      <Container>
        <h2 className="text-center text-3xl font-bold text-gray-900">{t("features.title")}</h2>
        <div className="mt-12 grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
          {features.map(({ Icon, title, text }) => (
            <div
              key={title}
              className="rounded-xl border border-gray-200 bg-white p-6 text-center transition-shadow duration-300 hover:shadow-lg"
            >
              <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-xl bg-primary-50">
                <Icon className="h-7 w-7 text-primary-700" />
              </div>
              <h3 className="mt-4 text-xl font-semibold text-gray-900">{title}</h3>
              <p className="mt-2 text-gray-600">{text}</p>
            </div>
          ))}
        </div>
      </Container>
    </section>
  );
}
