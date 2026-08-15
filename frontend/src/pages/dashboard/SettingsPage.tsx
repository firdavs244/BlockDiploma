import { useState } from "react";
import { useDocumentTitle } from "../../hooks/useDocumentTitle";
import { useAuthStore } from "../../store/auth";
import { changePassword } from "../../api/auth";
import { Button } from "../../components/ui/Button";
import { AlertCircle, CheckCircle, Settings } from "lucide-react";
import { Badge } from "../../components/ui/Badge";
import { roleLabel } from "../../utils/format";

export default function SettingsPage() {
  useDocumentTitle("Sozlamalar — BlockDiploma");
  const user = useAuthStore((s) => s.user);

  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [success, setSuccess] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSuccess("");

    if (newPassword.length < 8) {
      setError("Yangi parol kamida 8 ta belgidan iborat bo'lishi kerak.");
      return;
    }
    if (newPassword !== confirmPassword) {
      setError("Parollar mos kelmaydi.");
      return;
    }

    setIsLoading(true);
    try {
      await changePassword({ current_password: currentPassword, new_password: newPassword });
      setSuccess("Parol muvaffaqiyatli o'zgartirildi.");
      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");
    } catch {
      setError("Joriy parol noto'g'ri yoki xatolik yuz berdi.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <Settings className="h-6 w-6 text-gray-500" />
        <h1 className="text-xl font-semibold text-gray-900">Sozlamalar</h1>
      </div>

      {/* Profile Info */}
      <div className="rounded-xl border border-gray-200 bg-white p-6">
        <h2 className="mb-4 text-lg font-medium text-gray-900">Profil ma'lumotlari</h2>
        <div className="grid gap-3 sm:grid-cols-2">
          <div>
            <span className="text-sm text-gray-500">Ism</span>
            <p className="font-medium text-gray-900">{user?.full_name}</p>
          </div>
          <div>
            <span className="text-sm text-gray-500">Email</span>
            <p className="font-medium text-gray-900">{user?.email}</p>
          </div>
          <div>
            <span className="text-sm text-gray-500">Rol</span>
            <p><Badge variant="info">{user ? roleLabel(user.role) : ""}</Badge></p>
          </div>
          {user?.university_name && (
            <div>
              <span className="text-sm text-gray-500">Universitet</span>
              <p className="font-medium text-gray-900">{user.university_name}</p>
            </div>
          )}
        </div>
      </div>

      {/* Password Change */}
      <div className="rounded-xl border border-gray-200 bg-white p-6">
        <h2 className="mb-4 text-lg font-medium text-gray-900">Parolni o'zgartirish</h2>

        {success && (
          <div className="mb-4 flex items-center gap-2 rounded-lg bg-green-50 p-3">
            <CheckCircle className="h-4 w-4 text-green-500" />
            <p className="text-sm text-green-700">{success}</p>
          </div>
        )}
        {error && (
          <div className="mb-4 flex items-center gap-2 rounded-lg bg-red-50 p-3">
            <AlertCircle className="h-4 w-4 text-red-500" />
            <p className="text-sm text-red-700">{error}</p>
          </div>
        )}

        <form onSubmit={handleSubmit} className="max-w-md space-y-4">
          <div>
            <label className="mb-1 block text-sm font-medium text-gray-700">Joriy parol</label>
            <input
              type="password"
              value={currentPassword}
              onChange={(e) => setCurrentPassword(e.target.value)}
              required
              className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500"
            />
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium text-gray-700">Yangi parol</label>
            <input
              type="password"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              required
              minLength={8}
              className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500"
            />
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium text-gray-700">Yangi parolni tasdiqlash</label>
            <input
              type="password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              required
              minLength={8}
              className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500"
            />
          </div>
          <Button type="submit" loading={isLoading}>
            Parolni o'zgartirish
          </Button>
        </form>
      </div>
    </div>
  );
}
