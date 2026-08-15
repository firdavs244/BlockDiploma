import { useState } from "react";
import { Modal } from "../ui/Modal";
import { Button } from "../ui/Button";

interface RevokeDialogProps {
  isOpen: boolean;
  onClose: () => void;
  onConfirm: (reason: string) => void;
  diplomaNumber: string;
  isLoading?: boolean;
}

export function RevokeDialog({ isOpen, onClose, onConfirm, diplomaNumber, isLoading }: RevokeDialogProps) {
  const [reason, setReason] = useState("");
  const [error, setError] = useState("");

  const handleConfirm = () => {
    if (reason.trim().length < 10) {
      setError("Sabab kamida 10 ta belgi bo'lishi kerak");
      return;
    }
    onConfirm(reason.trim());
    setReason("");
    setError("");
  };

  const handleClose = () => {
    setReason("");
    setError("");
    onClose();
  };

  return (
    <Modal isOpen={isOpen} onClose={handleClose} title="Diplomni bekor qilish">
      <p className="mb-4 text-sm text-gray-600">
        Diplom <strong>{diplomaNumber}</strong> ni bekor qilmoqchimisiz? Bu amalni ortga qaytarib bo'lmaydi.
      </p>
      <div className="mb-4">
        <label className="mb-1 block text-sm font-medium text-gray-700">Bekor qilish sababi</label>
        <textarea
          value={reason}
          onChange={(e) => {
            setReason(e.target.value);
            setError("");
          }}
          placeholder="Sabab kiriting (kamida 10 ta belgi)"
          rows={3}
          className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500"
        />
        {error && <p className="mt-1 text-xs text-red-500">{error}</p>}
      </div>
      <div className="flex justify-end gap-3">
        <Button variant="ghost" onClick={handleClose} disabled={isLoading}>
          Orqaga
        </Button>
        <Button variant="danger" onClick={handleConfirm} loading={isLoading}>
          Bekor qilish
        </Button>
      </div>
    </Modal>
  );
}
