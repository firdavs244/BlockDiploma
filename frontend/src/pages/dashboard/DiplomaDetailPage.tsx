import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { DiplomaDetail } from "../../components/diplomas/DiplomaDetail";
import { RevokeDialog } from "../../components/diplomas/RevokeDialog";
import { Spinner } from "../../components/ui/Spinner";
import { useDocumentTitle } from "../../hooks/useDocumentTitle";
import { useDiplomaStore } from "../../store/diploma";
import { useNotificationStore } from "../../store/notification";
import { getDiplomaQR, getDiplomaHistory } from "../../api/diplomas";
import type { DiplomaVersion, QRData } from "../../types";

export default function DiplomaDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { currentDiploma, isLoading, fetchDiploma, revokeDiploma } = useDiplomaStore();
  const addNotification = useNotificationStore((s) => s.addNotification);

  const [qrData, setQrData] = useState<QRData | null>(null);
  const [history, setHistory] = useState<DiplomaVersion[]>([]);
  const [revokeOpen, setRevokeOpen] = useState(false);
  const [revokeLoading, setRevokeLoading] = useState(false);

  useDocumentTitle(
    currentDiploma ? `${currentDiploma.diploma_number} — BlockDiploma` : "Diplom — BlockDiploma"
  );

  useEffect(() => {
    if (id) {
      fetchDiploma(id);
      getDiplomaQR(id).then(setQrData).catch(() => {});
      getDiplomaHistory(id).then(setHistory).catch(() => {});
    }
  }, [id, fetchDiploma]);

  const handleRevoke = async (reason: string) => {
    if (!id) return;
    setRevokeLoading(true);
    try {
      await revokeDiploma(id, reason);
      addNotification({ type: "success", title: "Diplom bekor qilindi" });
      setRevokeOpen(false);
    } catch {
      addNotification({ type: "error", title: "Bekor qilishda xatolik" });
    } finally {
      setRevokeLoading(false);
    }
  };

  if (isLoading || !currentDiploma) {
    return (
      <div className="flex items-center justify-center py-20">
        <Spinner size="lg" />
      </div>
    );
  }

  return (
    <>
      <DiplomaDetail
        diploma={currentDiploma}
        qrData={qrData}
        history={history}
        onRevoke={() => setRevokeOpen(true)}
      />
      <RevokeDialog
        isOpen={revokeOpen}
        onClose={() => setRevokeOpen(false)}
        onConfirm={handleRevoke}
        diplomaNumber={currentDiploma.diploma_number}
        isLoading={revokeLoading}
      />
    </>
  );
}
