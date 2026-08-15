import { Badge } from "../ui/Badge";
import { Button } from "../ui/Button";
import { formatDate } from "../../utils/format";
import type { University } from "../../types";

interface UniversityCardProps {
  university: University;
  showActions?: boolean;
  onEdit?: () => void;
  onToggleActive?: () => void;
}

export function UniversityCard({ university, showActions, onEdit, onToggleActive }: UniversityCardProps) {
  return (
    <div className="rounded-xl border border-gray-200 bg-white p-6">
      <div className="flex items-start justify-between">
        <div>
          <h3 className="text-lg font-bold text-gray-900">{university.name}</h3>
          <div className="mt-1 flex items-center gap-2">
            <Badge variant="info">{university.code}</Badge>
            <Badge variant={university.is_active ? "success" : "error"}>
              {university.is_active ? "Faol" : "Nofaol"}
            </Badge>
          </div>
        </div>
      </div>
      <dl className="mt-4 space-y-2 text-sm">
        {university.address && (
          <div className="flex justify-between">
            <dt className="text-gray-500">Manzil</dt>
            <dd className="text-gray-900">{university.address}</dd>
          </div>
        )}
        {university.phone && (
          <div className="flex justify-between">
            <dt className="text-gray-500">Telefon</dt>
            <dd className="text-gray-900">{university.phone}</dd>
          </div>
        )}
        {university.email && (
          <div className="flex justify-between">
            <dt className="text-gray-500">Email</dt>
            <dd className="text-gray-900">{university.email}</dd>
          </div>
        )}
        <div className="flex justify-between">
          <dt className="text-gray-500">Yaratilgan</dt>
          <dd className="text-gray-900">{formatDate(university.created_at)}</dd>
        </div>
      </dl>
      {showActions && (
        <div className="mt-4 flex gap-2 border-t border-gray-100 pt-4">
          {onEdit && (
            <Button variant="outline" size="sm" onClick={onEdit}>
              Tahrirlash
            </Button>
          )}
          {onToggleActive && (
            <Button
              variant={university.is_active ? "danger" : "primary"}
              size="sm"
              onClick={onToggleActive}
            >
              {university.is_active ? "To'xtatish" : "Faollashtirish"}
            </Button>
          )}
        </div>
      )}
    </div>
  );
}
