import { useState, useRef } from "react";
import { Upload, X, AlertCircle, CheckCircle } from "lucide-react";
import { Button } from "../ui/Button";
import { batchCreateDiplomas } from "../../api/diplomas";
import type { DiplomaCreateRequest, BatchCreateResult } from "../../types";

interface BatchImportModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: () => void;
}

export function BatchImportModal({ isOpen, onClose, onSuccess }: BatchImportModalProps) {
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState<BatchCreateResult | null>(null);
  const [error, setError] = useState("");
  const fileRef = useRef<HTMLInputElement>(null);

  if (!isOpen) return null;

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setError("");
    setResult(null);

    try {
      const text = await file.text();
      const parsed = JSON.parse(text) as DiplomaCreateRequest[];
      if (!Array.isArray(parsed) || parsed.length === 0) {
        setError("Fayl to'g'ri formatda emas. JSON massiv bo'lishi kerak.");
        return;
      }
      if (parsed.length > 100) {
        setError("Bir vaqtda 100 tadan ortiq diplom kiritish mumkin emas.");
        return;
      }

      setIsLoading(true);
      const res = await batchCreateDiplomas(parsed);
      setResult(res);
      if (res.created > 0) onSuccess();
    } catch {
      setError("Xatolik yuz berdi. JSON formatini tekshiring.");
    } finally {
      setIsLoading(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  };

  const handleClose = () => {
    setResult(null);
    setError("");
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50">
      <div className="w-full max-w-lg rounded-xl bg-white p-6 shadow-xl">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-gray-900">Diplomlarni import qilish</h2>
          <button onClick={handleClose} className="text-gray-400 hover:text-gray-600">
            <X className="h-5 w-5" />
          </button>
        </div>

        <p className="mb-4 text-sm text-gray-600">
          JSON faylni tanlang. Fayl formatidagi diplomlar massivi:{" "}
          <code className="rounded bg-gray-100 px-1 text-xs">
            {"[{\"diploma_number\": \"AA 0000001\", ...}]"}
          </code>
        </p>

        <label className="flex cursor-pointer flex-col items-center gap-2 rounded-lg border-2 border-dashed border-gray-300 p-6 transition-colors hover:border-primary-500">
          <Upload className="h-8 w-8 text-gray-400" />
          <span className="text-sm text-gray-600">JSON faylni tanlang</span>
          <input
            ref={fileRef}
            type="file"
            accept=".json"
            onChange={handleFileUpload}
            className="hidden"
            disabled={isLoading}
          />
        </label>

        {isLoading && (
          <p className="mt-4 text-center text-sm text-gray-500">Yuklanmoqda...</p>
        )}

        {error && (
          <div className="mt-4 flex items-start gap-2 rounded-lg bg-red-50 p-3">
            <AlertCircle className="mt-0.5 h-4 w-4 text-red-500" />
            <p className="text-sm text-red-700">{error}</p>
          </div>
        )}

        {result && (
          <div className="mt-4 space-y-2">
            <div className="flex items-start gap-2 rounded-lg bg-green-50 p-3">
              <CheckCircle className="mt-0.5 h-4 w-4 text-green-500" />
              <div className="text-sm text-green-700">
                <p>Jami: {result.total}, Yaratildi: {result.created}, Xatolik: {result.failed}</p>
              </div>
            </div>
            {result.errors.length > 0 && (
              <div className="max-h-32 overflow-y-auto rounded-lg bg-red-50 p-3">
                {result.errors.map((err, i) => (
                  <p key={i} className="text-xs text-red-600">
                    #{err.index + 1} ({err.diploma_number}): {err.error}
                  </p>
                ))}
              </div>
            )}
          </div>
        )}

        <div className="mt-6 flex justify-end">
          <Button variant="outline" size="sm" onClick={handleClose}>
            Yopish
          </Button>
        </div>
      </div>
    </div>
  );
}
