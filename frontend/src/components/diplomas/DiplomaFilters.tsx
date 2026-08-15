import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Plus, Upload } from "lucide-react";
import { SearchInput } from "../ui/SearchInput";
import { Button } from "../ui/Button";
import { ExportButton } from "./ExportButton";
import { BatchImportModal } from "./BatchImportModal";
import { useAuthStore } from "../../store/auth";
import type { DiplomaStatus, Degree } from "../../types";

interface DiplomaFiltersProps {
  filters: { status: DiplomaStatus | ""; search: string; degree: Degree | ""; year: string };
  onFilterChange: (key: "status" | "search" | "degree" | "year", value: string) => void;
  onRefresh?: () => void;
}

const statusOptions: { value: DiplomaStatus | ""; label: string }[] = [
  { value: "", label: "Barchasi" },
  { value: "ACTIVE", label: "Faol" },
  { value: "PENDING", label: "Kutilmoqda" },
  { value: "REVOKED", label: "Bekor qilingan" },
];

const degreeOptions: { value: Degree | ""; label: string }[] = [
  { value: "", label: "Barcha darajalar" },
  { value: "BACHELOR", label: "Bakalavr" },
  { value: "MASTER", label: "Magistr" },
  { value: "PHD", label: "PhD" },
  { value: "DSC", label: "DSc" },
];

const currentYear = new Date().getFullYear();
const yearOptions = [
  { value: "", label: "Barcha yillar" },
  ...Array.from({ length: 10 }, (_, i) => {
    const y = currentYear - i;
    return { value: String(y), label: String(y) };
  }),
];

export function DiplomaFilters({ filters, onFilterChange, onRefresh }: DiplomaFiltersProps) {
  const navigate = useNavigate();
  const user = useAuthStore((s) => s.user);
  const canCreate = user?.role === "UNIVERSITY_ADMIN" || user?.role === "UNIVERSITY_OPERATOR";
  const [batchOpen, setBatchOpen] = useState(false);

  return (
    <>
      <div className="flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:items-center sm:justify-between">
        <div className="flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:items-center">
          <div className="w-full sm:w-64">
            <SearchInput
              value={filters.search}
              onChange={(v) => onFilterChange("search", v)}
              placeholder="Ism yoki raqam bo'yicha qidirish"
            />
          </div>
          <select
            value={filters.status}
            onChange={(e) => onFilterChange("status", e.target.value)}
            className="rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500"
          >
            {statusOptions.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
          <select
            value={filters.degree}
            onChange={(e) => onFilterChange("degree", e.target.value)}
            className="rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500"
          >
            {degreeOptions.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
          <select
            value={filters.year}
            onChange={(e) => onFilterChange("year", e.target.value)}
            className="rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500"
          >
            {yearOptions.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
        </div>
        <div className="flex items-center gap-2">
          <ExportButton />
          {canCreate && (
            <>
              <Button variant="outline" size="sm" onClick={() => setBatchOpen(true)}>
                <Upload className="mr-1 h-4 w-4" />
                Import
              </Button>
              <Button variant="primary" size="sm" onClick={() => navigate("/dashboard/diplomas/create")}>
                <Plus className="mr-1 h-4 w-4" />
                Diplom chiqarish
              </Button>
            </>
          )}
        </div>
      </div>
      <BatchImportModal
        isOpen={batchOpen}
        onClose={() => setBatchOpen(false)}
        onSuccess={() => {
          setBatchOpen(false);
          onRefresh?.();
        }}
      />
    </>
  );
}
