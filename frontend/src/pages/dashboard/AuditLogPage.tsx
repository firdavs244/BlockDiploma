import { useEffect, useState } from "react";
import { Table, type Column } from "../../components/ui/Table";
import { Pagination } from "../../components/ui/Pagination";
import { useDocumentTitle } from "../../hooks/useDocumentTitle";
import { useAuthStore } from "../../store/auth";
import { formatDateTime } from "../../utils/format";
import { get } from "../../api/client";
import type { ApiResponse, AuditLogEntry, PaginationMeta } from "../../types";

export default function AuditLogPage() {
  useDocumentTitle("Audit log — BlockDiploma");
  const user = useAuthStore((s) => s.user);

  const [entries, setEntries] = useState<AuditLogEntry[]>([]);
  const [pagination, setPagination] = useState<PaginationMeta | null>(null);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);

  const isAdmin = user?.role === "SUPER_ADMIN" || user?.role === "MINISTRY";

  useEffect(() => {
    if (!isAdmin) return;
    setLoading(true);
    get<ApiResponse<AuditLogEntry[]>>(`/admin/audit-logs?page=${page}&size=20`)
      .then((r) => {
        setEntries(r.data);
        setPagination(r.meta ?? null);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [page, isAdmin]);

  if (!isAdmin) {
    return <p className="py-10 text-center text-gray-500">Ruxsat yo'q</p>;
  }

  const columns: Column<AuditLogEntry>[] = [
    {
      key: "created_at",
      header: "Sana",
      render: (e) => <span className="text-xs text-gray-500">{formatDateTime(e.created_at)}</span>,
      width: "180px",
    },
    {
      key: "user_name",
      header: "Foydalanuvchi",
      render: (e) => <span>{e.user_name ?? "Tizim"}</span>,
    },
    { key: "action", header: "Amal" },
    {
      key: "details",
      header: "Tafsilotlar",
      render: (e) => (
        <span className="max-w-[200px] truncate inline-block text-xs text-gray-500">
          {e.entity_type}{e.entity_id ? ` #${e.entity_id.slice(0, 8)}` : ""}
        </span>
      ),
    },
  ];

  return (
    <div className="space-y-4">
      <div className="rounded-xl border border-gray-200 bg-white">
        <Table<AuditLogEntry>
          columns={columns}
          data={entries}
          isLoading={loading}
          emptyMessage="Audit yozuvlari topilmadi"
          rowKey="id"
        />
        {pagination && pagination.pages > 1 && (
          <div className="border-t border-gray-100 px-4">
            <Pagination
              currentPage={pagination.page}
              totalPages={pagination.pages}
              onPageChange={setPage}
            />
          </div>
        )}
      </div>
    </div>
  );
}
