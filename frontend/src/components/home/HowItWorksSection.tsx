import { Upload, QrCode, CheckCircle2 } from "lucide-react";
import { Container } from "../ui/Container";
import { useTranslation } from "../../i18n";

export function HowItWorksSection() {
  const { t } = useTranslation();

  const steps = [
    {
      num: "1",
      Icon: Upload,
      title: t("how.step1.title"),
      text: t("how.step1.text"),
    },
    {
      num: "2",
      Icon: QrCode,
      title: t("how.step2.title"),
      text: t("how.step2.text"),
    },
    {
      num: "3",
      Icon: CheckCircle2,
      title: t("how.step3.title"),
      text: t("how.step3.text"),
    },
  ];

  return (
    <section className="bg-gray-50 py-16 md:py-24">
      <Container>
        <h2 className="text-center text-3xl font-bold text-gray-900">{t("how.title")}</h2>
        <div className="relative mt-12 grid gap-8 sm:grid-cols-3">
          {/* Dashed connector line (desktop) */}
          <div className="absolute left-[16.67%] right-[16.67%] top-8 hidden border-t-2 border-dashed border-primary-300 sm:block" />

          {steps.map(({ num, Icon, title, text }) => (
            <div key={num} className="relative text-center">
              <div className="relative z-10 mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-primary-700 text-2xl font-bold text-white">
                {num}
              </div>
              <div className="mt-4 flex items-center justify-center gap-2">
                <Icon className="h-5 w-5 text-primary-600" />
                <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
              </div>
              <p className="mt-2 text-gray-600">{text}</p>
            </div>
          ))}
        </div>
      </Container>
    </section>
  );
}
