import { useEffect, useState } from "react";
import { Plus } from "lucide-react";
import { UniversityCard } from "../../components/universities/UniversityCard";
import { UniversityForm } from "../../components/universities/UniversityForm";
import { SearchInput } from "../../components/ui/SearchInput";
import { Spinner } from "../../components/ui/Spinner";
import { Modal } from "../../components/ui/Modal";
import { Button } from "../../components/ui/Button";
import { useDocumentTitle } from "../../hooks/useDocumentTitle";
import { useAuthStore } from "../../store/auth";
import { useNotificationStore } from "../../store/notification";
import * as universityApi from "../../api/universities";
import type { University, UniversityCreateRequest } from "../../types";

export default function UniversitiesPage() {
  useDocumentTitle("Universitetlar — BlockDiploma");
  const user = useAuthStore((s) => s.user);
  const addNotification = useNotificationStore((s) => s.addNotification);

  const [universities, setUniversities] = useState<University[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [showCreate, setShowCreate] = useState(false);
  const [creating, setCreating] = useState(false);

  const isAdmin = user?.role === "SUPER_ADMIN" || user?.role === "MINISTRY";

  useEffect(() => {
    setLoading(true);
    universityApi
      .listUniversities({ size: 100, search: search || undefined })
      .then((r) => setUniversities(r.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [search]);

  const handleCreate = async (data: UniversityCreateRequest) => {
    setCreating(true);
    try {
      const uni = await universityApi.createUniversity(data);
      setUniversities((prev) => [uni, ...prev]);
      setShowCreate(false);
      addNotification({ type: "success", title: "Universitet yaratildi" });
    } catch {
      addNotification({ type: "error", title: "Yaratishda xatolik" });
    } finally {
      setCreating(false);
    }
  };

  const handleToggleActive = async (uni: University) => {
    try {
      const updated = uni.is_active
        ? await universityApi.deactivateUniversity(uni.id)
        : await universityApi.reactivateUniversity(uni.id);
      setUniversities((prev) => prev.map((u) => (u.id === uni.id ? updated : u)));
      addNotification({ type: "success", title: uni.is_active ? "To'xtatildi" : "Faollashtirildi" });
    } catch {
      addNotification({ type: "error", title: "Xatolik yuz berdi" });
    }
  };

  if (!isAdmin) {
    return <p className="py-10 text-center text-gray-500">Ruxsat yo'q</p>;
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="w-full sm:w-64">
          <SearchInput value={search} onChange={setSearch} placeholder="Universitet qidirish" />
        </div>
        <Button variant="primary" size="sm" onClick={() => setShowCreate(true)}>
          <Plus className="mr-1 h-4 w-4" />
          Universitet qo'shish
        </Button>
      </div>

      {loading ? (
        <div className="flex justify-center py-10"><Spinner size="lg" /></div>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {universities.map((uni) => (
            <UniversityCard
              key={uni.id}
              university={uni}
              showActions
              onToggleActive={() => handleToggleActive(uni)}
            />
          ))}
          {universities.length === 0 && (
            <p className="col-span-full py-10 text-center text-gray-500">Universitetlar topilmadi</p>
          )}
        </div>
      )}

      <Modal isOpen={showCreate} onClose={() => setShowCreate(false)} title="Yangi universitet">
        <UniversityForm onSubmit={handleCreate} isLoading={creating} onCancel={() => setShowCreate(false)} />
      </Modal>
    </div>
  );
}
