import { useState } from "react";
import { Button } from "../ui/Button";
import { Input } from "../ui/Input";
import { Select } from "../ui/Select";
import { formatDiplomaNumber, isValidDiplomaNumber } from "../../utils/validation";
import type { DiplomaCreateRequest, Degree, EducationForm } from "../../types";

interface DiplomaFormProps {
  initialData?: Partial<DiplomaCreateRequest>;
  onSubmit: (data: DiplomaCreateRequest) => void;
  isLoading: boolean;
  onCancel?: () => void;
}

interface FormErrors {
  [key: string]: string;
}

export function DiplomaForm({ initialData, onSubmit, isLoading, onCancel }: DiplomaFormProps) {
  const [form, setForm] = useState<Partial<DiplomaCreateRequest>>({
    diploma_number: "",
    diploma_serial: "",
    student_full_name: "",
    student_full_name_en: "",
    student_pin: "",
    faculty: "",
    speciality: "",
    specialization_name: "",
    degree: "BACHELOR" as Degree,
    education_form: "KUNDUZGI" as EducationForm,
    ...initialData,
  });
  const [errors, setErrors] = useState<FormErrors>({});

  const set = (key: string, value: string | number | undefined) => {
    setForm((prev) => ({ ...prev, [key]: value }));
    setErrors((prev) => {
      const copy = { ...prev };
      delete copy[key];
      return copy;
    });
  };

  const validate = (): boolean => {
    const e: FormErrors = {};
    if (!form.student_full_name?.trim()) e.student_full_name = "Majburiy maydon";
    if (!form.diploma_number?.trim()) e.diploma_number = "Majburiy maydon";
    else if (!isValidDiplomaNumber(form.diploma_number))
      e.diploma_number = "Format: AA 0012345";
    if (!form.degree) e.degree = "Majburiy maydon";
    if (!form.education_form) e.education_form = "Majburiy maydon";
    if (!form.graduation_year) e.graduation_year = "Majburiy maydon";
    else if (form.graduation_year < 1950 || form.graduation_year > 2030)
      e.graduation_year = "1950—2030 oralig'ida bo'lishi kerak";
    if (form.gpa !== undefined && form.gpa !== null && Number(form.gpa) < 0)
      e.gpa = "0 dan 5 gacha";
    setErrors(e);
    return Object.keys(e).length === 0;
  };

  const handleSubmit = (ev: React.FormEvent) => {
    ev.preventDefault();
    if (!validate()) return;
    onSubmit(form as DiplomaCreateRequest);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-8">
      {/* Section 1 */}
      <section>
        <h3 className="mb-4 text-lg font-semibold text-gray-900">Talaba ma'lumotlari</h3>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <Input
            label="To'liq ism (o'zbek tilida)"
            value={form.student_full_name ?? ""}
            onChange={(e) => set("student_full_name", e.target.value)}
            error={errors.student_full_name}
            required
          />
          <Input
            label="To'liq ism (ingliz tilida)"
            value={form.student_full_name_en ?? ""}
            onChange={(e) => set("student_full_name_en", e.target.value)}
          />
          <Input
            label="JSHIR (PIN)"
            value={form.student_pin ?? ""}
            onChange={(e) => set("student_pin", e.target.value)}
          />
        </div>
      </section>

      {/* Section 2 */}
      <section>
        <h3 className="mb-4 text-lg font-semibold text-gray-900">Diplom ma'lumotlari</h3>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <Input
            label="Diplom raqami"
            value={form.diploma_number ?? ""}
            onChange={(e) => set("diploma_number", formatDiplomaNumber(e.target.value))}
            error={errors.diploma_number}
            placeholder="AA 0012345"
            required
          />
          <Input
            label="Diplom seriyasi"
            value={form.diploma_serial ?? ""}
            onChange={(e) => set("diploma_serial", e.target.value)}
          />
          <Select
            label="Daraja"
            value={form.degree ?? "BACHELOR"}
            onChange={(val) => set("degree", val)}
            error={errors.degree}
            options={[
              { value: "BACHELOR", label: "Bakalavr" },
              { value: "MASTER", label: "Magistr" },
              { value: "PHD", label: "PhD" },
              { value: "DSC", label: "Fan doktori" },
            ]}
          />
          <Select
            label="Ta'lim shakli"
            value={form.education_form ?? "KUNDUZGI"}
            onChange={(val) => set("education_form", val)}
            error={errors.education_form}
            options={[
              { value: "KUNDUZGI", label: "Kunduzgi" },
              { value: "SIRTQI", label: "Sirtqi" },
              { value: "KECHKI", label: "Kechki" },
            ]}
          />

        </div>
      </section>

      {/* Section 3 */}
      <section>
        <h3 className="mb-4 text-lg font-semibold text-gray-900">Ta'lim ma'lumotlari</h3>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <Input
            label="Fakultet"
            value={form.faculty ?? ""}
            onChange={(e) => set("faculty", e.target.value)}
          />
          <Input
            label="Mutaxassislik (speciality)"
            value={form.speciality ?? ""}
            onChange={(e) => set("speciality", e.target.value)}
          />
          <Input
            label="Mutaxassislik nomi"
            value={form.specialization_name ?? ""}
            onChange={(e) => set("specialization_name", e.target.value)}
          />

          <Input
            label="Bitirgan yili"
            type="number"
            value={form.graduation_year?.toString() ?? ""}
            onChange={(e) => set("graduation_year", e.target.value ? Number(e.target.value) : undefined)}
            error={errors.graduation_year}
            required
          />
          <Input
            label="O'rtacha ball (GPA)"
            value={form.gpa ?? ""}
            onChange={(e) => set("gpa", e.target.value)}
            error={errors.gpa}
          />
        </div>
      </section>

      <div className="flex items-center gap-4 border-t border-gray-200 pt-6">
        <Button type="submit" variant="primary" loading={isLoading}>
          {isLoading ? "Saqlanmoqda..." : "Saqlash"}
        </Button>
        {onCancel && (
          <button type="button" onClick={onCancel} className="text-sm text-gray-500 hover:text-gray-700">
            Bekor qilish
          </button>
        )}
      </div>
    </form>
  );
}
