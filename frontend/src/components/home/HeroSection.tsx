import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { Search } from "lucide-react";
import { Badge } from "../ui/Badge";
import { formatDiplomaNumber } from "../../utils/validation";
import { useTranslation } from "../../i18n";

export function HeroSection() {
  const { t } = useTranslation();
  const [number, setNumber] = useState("");
  const [code, setCode] = useState("");
  const navigate = useNavigate();

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const trimmedNumber = number.trim();
    const trimmedCode = code.trim().toUpperCase();
    if (trimmedNumber && trimmedCode) {
      navigate(`/verify?number=${encodeURIComponent(trimmedNumber)}&code=${encodeURIComponent(trimmedCode)}`);
    }
  };

  return (
    <section className="relative bg-gradient-to-br from-primary-700 via-primary-800 to-primary-900 px-4 py-20 text-white sm:py-28">
      <div className="mx-auto max-w-4xl text-center">
        <Badge variant="info" className="border-white/30 bg-white/10 text-white">
          {t("hero.badge")}
        </Badge>

        <h1 className="mt-6 text-4xl font-extrabold tracking-tight sm:text-5xl lg:text-6xl">
          {t("hero.title")}
        </h1>
        <p className="mx-auto mt-6 max-w-2xl text-lg text-primary-100 sm:text-xl">
          {t("hero.subtitle")}
        </p>

        <form
          onSubmit={handleSubmit}
          className="mx-auto mt-10 flex max-w-2xl flex-col gap-3 sm:flex-row"
        >
          <input
            type="text"
            value={number}
            onChange={(e) => setNumber(formatDiplomaNumber(e.target.value))}
            placeholder={t("hero.search_placeholder")}
            className="flex-1 rounded-lg border-0 px-4 py-3 text-gray-900 placeholder:text-gray-400 focus:outline-none focus:ring-2 focus:ring-secondary-400"
            maxLength={10}
          />
          <input
            type="text"
            value={code}
            onChange={(e) => setCode(e.target.value.toUpperCase())}
            placeholder={t("hero.university_placeholder")}
            className="rounded-lg border-0 px-4 py-3 text-gray-900 placeholder:text-gray-400 focus:outline-none focus:ring-2 focus:ring-secondary-400 sm:w-48"
          />
          <button
            type="submit"
            className="inline-flex items-center justify-center gap-2 rounded-lg bg-secondary-500 px-6 py-3 font-semibold text-white transition-colors hover:bg-secondary-600"
          >
            <Search className="h-5 w-5" />
            {t("hero.search_button")}
          </button>
        </form>

        <p className="mt-4 text-sm text-primary-200">
          {t("hero.free_note")}
        </p>
      </div>

      <div className="hero-wave">
        <svg viewBox="0 0 1200 60" preserveAspectRatio="none">
          <path d="M0,30 C300,60 900,0 1200,30 L1200,60 L0,60 Z" fill="white" />
        </svg>
      </div>
    </section>
  );
}
