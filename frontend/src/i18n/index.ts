import { create } from "zustand";
import { uz } from "./uz";
import { ru } from "./ru";
import { en } from "./en";

export type Locale = "uz" | "ru" | "en";

const STORAGE_KEY = "blockdiploma_locale";

const translations: Record<Locale, Record<string, string>> = { uz, ru, en };

function getSavedLocale(): Locale {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved === "uz" || saved === "ru" || saved === "en") return saved;
  } catch {
    // localStorage not available
  }
  return "uz";
}

interface I18nState {
  locale: Locale;
  setLocale: (locale: Locale) => void;
}

export const useI18nStore = create<I18nState>((set) => ({
  locale: getSavedLocale(),
  setLocale: (locale: Locale) => {
    localStorage.setItem(STORAGE_KEY, locale);
    set({ locale });
  },
}));

export function useTranslation() {
  const { locale, setLocale } = useI18nStore();

  function t(key: string): string {
    return translations[locale]?.[key] ?? translations.uz[key] ?? key;
  }

  return { t, locale, setLocale };
}

export const localeLabels: Record<Locale, string> = {
  uz: "O'zbek",
  ru: "Русский",
  en: "English",
};
