import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { UniversityCard } from "../../components/universities/UniversityCard";
import { UniversityForm } from "../../components/universities/UniversityForm";
import { Spinner } from "../../components/ui/Spinner";
import { Modal } from "../../components/ui/Modal";
import { useDocumentTitle } from "../../hooks/useDocumentTitle";
import { useAuthStore } from "../../store/auth";
import { useNotificationStore } from "../../store/notification";
import * as universityApi from "../../api/universities";
import type { University, UniversityCreateRequest } from "../../types";

export default function UniversityPage() {
  useDocumentTitle("Universitet — BlockDiploma");
  const user = useAuthStore((s) => s.user);
  const navigate = useNavigate();
  const addNotification = useNotificationStore((s) => s.addNotification);

  const [university, setUniversity] = useState<University | null>(null);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(false);
  const [saving, setSaving] = useState(false);

  // Redirect admin/ministry to universities list
  useEffect(() => {
    if (user?.role === "SUPER_ADMIN" || user?.role === "MINISTRY") {
      navigate("/dashboard/universities", { replace: true });
    }
  }, [user?.role, navigate]);

  useEffect(() => {
    if (user?.university_id) {
      universityApi
        .getUniversity(user.university_id)
        .then(setUniversity)
        .catch(() => {})
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, [user?.university_id]);

  const handleUpdate = async (data: UniversityCreateRequest) => {
    if (!university) return;
    setSaving(true);
    try {
      const updated = await universityApi.updateUniversity(university.id, data);
      setUniversity(updated);
      setEditing(false);
      addNotification({ type: "success", title: "Universitet yangilandi" });
    } catch {
      addNotification({ type: "error", title: "Yangilashda xatolik" });
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Spinner size="lg" />
      </div>
    );
  }

  if (!university) {
    return <p className="py-10 text-center text-gray-500">Universitet topilmadi</p>;
  }

  return (
    <div className="mx-auto max-w-2xl">
      <UniversityCard
        university={university}
        showActions={user?.role === "UNIVERSITY_ADMIN"}
        onEdit={() => setEditing(true)}
      />
      <Modal isOpen={editing} onClose={() => setEditing(false)} title="Universitetni tahrirlash">
        <UniversityForm
          initialData={{
            name: university.name,
            code: university.code,
            address: university.address ?? undefined,
            phone: university.phone ?? undefined,
            email: university.email ?? undefined,
            website: university.website ?? undefined,
          }}
          onSubmit={handleUpdate}
          isLoading={saving}
          onCancel={() => setEditing(false)}
        />
      </Modal>
    </div>
  );
}
