import { useState, type FormEvent, useEffect } from "react";
import { useSearchParams } from "react-router-dom";
import { Search, Hash } from "lucide-react";
import { Input } from "../ui/Input";
import { Button } from "../ui/Button";
import { Alert } from "../ui/Alert";
import { useVerificationStore } from "../../store/verification";
import { isValidDiplomaNumber, isValidHash, formatDiplomaNumber } from "../../utils/validation";
import { useTranslation } from "../../i18n";

type Tab = "number" | "hash";

export function SearchForm() {
  const { t } = useTranslation();
  const [searchParams] = useSearchParams();
  const [tab, setTab] = useState<Tab>("number");
  const [diplomaNumber, setDiplomaNumber] = useState("");
  const [universityCode, setUniversityCode] = useState("");
  const [hash, setHash] = useState("");
  const [errors, setErrors] = useState<Record<string, string>>({});

  const { verifyByNumber, verifyByHash, isLoading, error, clearError } = useVerificationStore();

  useEffect(() => {
    const num = searchParams.get("number");
    const code = searchParams.get("code");
    const hashParam = searchParams.get("hash");

    if (num && code) {
      setTab("number");
      setDiplomaNumber(num);
      setUniversityCode(code);
    } else if (hashParam) {
      setTab("hash");
      setHash(hashParam);
    }
  }, [searchParams]);

  const validateNumber = (): boolean => {
    const errs: Record<string, string> = {};
    if (!diplomaNumber.trim()) {
      errs.diplomaNumber = t("verify.err.number_required");
    } else if (!isValidDiplomaNumber(diplomaNumber.trim())) {
      errs.diplomaNumber = t("verify.err.number_format");
    }
    if (!universityCode.trim()) {
      errs.universityCode = t("verify.err.code_required");
    }
    setErrors(errs);
    return Object.keys(errs).length === 0;
  };

  const validateHash = (): boolean => {
    const errs: Record<string, string> = {};
    if (!hash.trim()) {
      errs.hash = t("verify.err.hash_required");
    } else if (!isValidHash(hash.trim())) {
      errs.hash = t("verify.err.hash_format");
    }
    setErrors(errs);
    return Object.keys(errs).length === 0;
  };

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    clearError();

    if (tab === "number") {
      if (!validateNumber()) return;
      verifyByNumber(diplomaNumber.trim(), universityCode.trim().toUpperCase());
    } else {
      if (!validateHash()) return;
      verifyByHash(hash.trim());
    }
  };

  return (
    <div>
      <div className="flex border-b border-gray-200">
        <button
          type="button"
          onClick={() => { setTab("number"); setErrors({}); clearError(); }}
          className={`flex items-center gap-2 border-b-2 px-4 py-3 text-sm font-medium transition-colors ${
            tab === "number"
              ? "border-primary-700 text-primary-700"
              : "border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700"
          }`}
        >
          <Search className="h-4 w-4" />
          {t("verify.tab.number")}
        </button>
        <button
          type="button"
          onClick={() => { setTab("hash"); setErrors({}); clearError(); }}
          className={`flex items-center gap-2 border-b-2 px-4 py-3 text-sm font-medium transition-colors ${
            tab === "hash"
              ? "border-primary-700 text-primary-700"
              : "border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700"
          }`}
        >
          <Hash className="h-4 w-4" />
          {t("verify.tab.hash")}
        </button>
      </div>

      <form onSubmit={handleSubmit} className="mt-6 space-y-4">
        {tab === "number" ? (
          <div className="grid gap-4 sm:grid-cols-2">
            <Input
              label={t("verify.diploma_number")}
              placeholder="AA 0012345"
              value={diplomaNumber}
              onChange={(e) => setDiplomaNumber(formatDiplomaNumber(e.target.value))}
              error={errors.diplomaNumber}
              leftIcon={<Search className="h-4 w-4" />}
              maxLength={10}
            />
            <Input
              label={t("verify.university_code")}
              placeholder="BUXDU"
              value={universityCode}
              onChange={(e) => setUniversityCode(e.target.value.toUpperCase())}
              error={errors.universityCode}
            />
          </div>
        ) : (
          <Input
            label={t("verify.hash_label")}
            placeholder={t("verify.hash_placeholder")}
            value={hash}
            onChange={(e) => setHash(e.target.value)}
            error={errors.hash}
            leftIcon={<Hash className="h-4 w-4" />}
            className="font-mono text-sm"
          />
        )}

        {error && (
          <Alert variant="error" onClose={clearError}>
            {error}
          </Alert>
        )}

        <Button type="submit" loading={isLoading} className="w-full sm:w-auto">
          <Search className="mr-2 h-4 w-4" />
          {t("verify.button")}
        </Button>
      </form>
    </div>
  );
}
