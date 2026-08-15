import { useState, useEffect } from "react";
import { Button } from "../ui/Button";
import { Input } from "../ui/Input";
import { Select } from "../ui/Select";
import * as universityApi from "../../api/universities";
import type { CreateUserRequest, UserRole, University } from "../../types";

interface UserFormProps {
  onSubmit: (data: CreateUserRequest) => void;
  isLoading: boolean;
  allowedRoles: UserRole[];
  onCancel?: () => void;
}

const roleLabels: Record<UserRole, string> = {
  SUPER_ADMIN: "Bosh administrator",
  MINISTRY: "Vazirlik",
  UNIVERSITY_ADMIN: "Universitet admini",
  UNIVERSITY_OPERATOR: "Universitet operatori",
};

export function UserForm({ onSubmit, isLoading, allowedRoles, onCancel }: UserFormProps) {
  const [form, setForm] = useState<Partial<CreateUserRequest>>({
    full_name: "",
    email: "",
    password: "",
    role: allowedRoles[0],
    university_id: "",
  });
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [universities, setUniversities] = useState<University[]>([]);

  useEffect(() => {
    universityApi.listUniversities({ active_only: true, size: 100 }).then((r) => {
      setUniversities(r.data);
    }).catch(() => {});
  }, []);

  const set = (key: string, value: string) => {
    setForm((prev) => ({ ...prev, [key]: value }));
    setErrors((prev) => { const c = { ...prev }; delete c[key]; return c; });
  };

  const needsUniversity = form.role === "UNIVERSITY_ADMIN" || form.role === "UNIVERSITY_OPERATOR";

  const validate = (): boolean => {
    const e: Record<string, string> = {};
    if (!form.full_name?.trim()) e.full_name = "Majburiy maydon";
    if (!form.email?.trim()) e.email = "Majburiy maydon";
    if (!form.password || form.password.length < 8) e.password = "Kamida 8 ta belgi";
    if (!form.role) e.role = "Majburiy maydon";
    if (needsUniversity && !form.university_id) e.university_id = "Majburiy maydon";
    setErrors(e);
    return Object.keys(e).length === 0;
  };

  const handleSubmit = (ev: React.FormEvent) => {
    ev.preventDefault();
    if (!validate()) return;
    onSubmit({
      ...form,
      university_id: needsUniversity ? form.university_id : undefined,
    } as CreateUserRequest);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <Input
        label="To'liq ism"
        value={form.full_name ?? ""}
        onChange={(e) => set("full_name", e.target.value)}
        error={errors.full_name}
        required
      />
      <Input
        label="Email"
        type="email"
        value={form.email ?? ""}
        onChange={(e) => set("email", e.target.value)}
        error={errors.email}
        required
      />
      <Input
        label="Parol"
        type="password"
        value={form.password ?? ""}
        onChange={(e) => set("password", e.target.value)}
        error={errors.password}
        required
      />
      <Select
        label="Rol"
        value={form.role ?? ""}
        onChange={(val) => set("role", val)}
        error={errors.role}
        options={allowedRoles.map((r) => ({ value: r, label: roleLabels[r] }))}
      />
      {needsUniversity && (
        <Select
          label="Universitet"
          value={form.university_id ?? ""}
          onChange={(val) => set("university_id", val)}
          error={errors.university_id}
          placeholder="Tanlang"
          options={universities.map((u) => ({ value: u.id, label: `${u.name} (${u.code})` }))}
        />
      )}
      <div className="flex items-center gap-4 border-t border-gray-200 pt-4">
        <Button type="submit" variant="primary" loading={isLoading}>Yaratish</Button>
        {onCancel && (
          <button type="button" onClick={onCancel} className="text-sm text-gray-500 hover:text-gray-700">
            Bekor qilish
          </button>
        )}
      </div>
    </form>
  );
}
