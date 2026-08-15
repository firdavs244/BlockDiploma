import { useState } from "react";
import { Button } from "../ui/Button";
import { Input } from "../ui/Input";
import type { UniversityCreateRequest } from "../../types";

interface UniversityFormProps {
  initialData?: Partial<UniversityCreateRequest>;
  onSubmit: (data: UniversityCreateRequest) => void;
  isLoading: boolean;
  onCancel?: () => void;
}

export function UniversityForm({ initialData, onSubmit, isLoading, onCancel }: UniversityFormProps) {
  const [form, setForm] = useState<Partial<UniversityCreateRequest>>({
    name: "",
    code: "",
    address: "",
    phone: "",
    email: "",
    website: "",
    ...initialData,
  });
  const [errors, setErrors] = useState<Record<string, string>>({});

  const set = (key: string, value: string) => {
    setForm((prev) => ({ ...prev, [key]: key === "code" ? value.toUpperCase() : value }));
    setErrors((prev) => { const c = { ...prev }; delete c[key]; return c; });
  };

  const validate = () => {
    const e: Record<string, string> = {};
    if (!form.name?.trim()) e.name = "Majburiy maydon";
    if (!form.code?.trim()) e.code = "Majburiy maydon";
    else if (form.code.length < 2 || form.code.length > 20) e.code = "2-20 belgi";
    setErrors(e);
    return Object.keys(e).length === 0;
  };

  const handleSubmit = (ev: React.FormEvent) => {
    ev.preventDefault();
    if (!validate()) return;
    onSubmit(form as UniversityCreateRequest);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <Input
        label="Universitet nomi"
        value={form.name ?? ""}
        onChange={(e) => set("name", e.target.value)}
        error={errors.name}
        required
      />
      <div className="grid gap-4 sm:grid-cols-2">
        <Input
          label="Kod"
          value={form.code ?? ""}
          onChange={(e) => set("code", e.target.value)}
          error={errors.code}
          placeholder="BUXDU"
          required
        />
        <Input
          label="Telefon"
          value={form.phone ?? ""}
          onChange={(e) => set("phone", e.target.value)}
        />
      </div>
      <Input
        label="Manzil"
        value={form.address ?? ""}
        onChange={(e) => set("address", e.target.value)}
      />
      <div className="grid gap-4 sm:grid-cols-2">
        <Input
          label="Email"
          value={form.email ?? ""}
          onChange={(e) => set("email", e.target.value)}
        />
        <Input
          label="Veb-sayt"
          value={form.website ?? ""}
          onChange={(e) => set("website", e.target.value)}
        />
      </div>
      <div className="flex items-center gap-4 border-t border-gray-200 pt-4">
        <Button type="submit" variant="primary" loading={isLoading}>Saqlash</Button>
        {onCancel && (
          <button type="button" onClick={onCancel} className="text-sm text-gray-500 hover:text-gray-700">
            Bekor qilish
          </button>
        )}
      </div>
    </form>
  );
}
