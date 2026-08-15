import { useNavigate } from "react-router-dom";
import { DiplomaForm } from "../../components/diplomas/DiplomaForm";
import { useDocumentTitle } from "../../hooks/useDocumentTitle";
import { useDiplomaStore } from "../../store/diploma";
import { useNotificationStore } from "../../store/notification";
import type { DiplomaCreateRequest } from "../../types";

export default function DiplomaCreatePage() {
  useDocumentTitle("Diplom chiqarish — BlockDiploma");
  const navigate = useNavigate();
  const { createDiploma, isLoading } = useDiplomaStore();
  const addNotification = useNotificationStore((s) => s.addNotification);

  const handleSubmit = async (data: DiplomaCreateRequest) => {
    try {
      await createDiploma(data);
      addNotification({
        type: "success",
        title: "Diplom muvaffaqiyatli yaratildi",
      });
      navigate("/dashboard/diplomas");
    } catch {
      addNotification({
        type: "error",
        title: "Diplom yaratishda xatolik yuz berdi",
      });
    }
  };

  return (
    <div className="mx-auto max-w-4xl">
      <h2 className="mb-6 text-2xl font-bold text-gray-900">Yangi diplom chiqarish</h2>
      <div className="rounded-xl border border-gray-200 bg-white p-6">
        <DiplomaForm onSubmit={handleSubmit} isLoading={isLoading} onCancel={() => navigate("/dashboard/diplomas")} />
      </div>
    </div>
  );
}
