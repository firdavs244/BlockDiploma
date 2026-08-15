import { useDocumentTitle } from "../hooks/useDocumentTitle";
import { HeroSection } from "../components/home/HeroSection";
import { FeaturesSection } from "../components/home/FeaturesSection";
import { HowItWorksSection } from "../components/home/HowItWorksSection";
import { StatsSection } from "../components/home/StatsSection";
import { CTASection } from "../components/home/CTASection";
import { useTranslation } from "../i18n";

export default function HomePage() {
  const { t } = useTranslation();
  useDocumentTitle(t("common.document_title"));

  return (
    <div>
      <HeroSection />
      <FeaturesSection />
      <HowItWorksSection />
      <StatsSection />
      <CTASection />
    </div>
  );
}
