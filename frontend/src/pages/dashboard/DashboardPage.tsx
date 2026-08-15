import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { FileCheck, CheckCircle2, XCircle, Search } from "lucide-react";
import { StatsCard } from "../../components/dashboard/StatsCard";
import { DiplomaTable } from "../../components/diplomas/DiplomaTable";
import { useDocumentTitle } from "../../hooks/useDocumentTitle";
import { useAuthStore } from "../../store/auth";
import { useDiplomaStore } from "../../store/diploma";
import { get } from "../../api/client";
import type { ApiResponse, AdminStats, UniversityStats } from "../../types";

export default function DashboardPage() {
  useDocumentTitle("Dashboard — BlockDiploma");
  const navigate = useNavigate();
  const user = useAuthStore((s) => s.user);
  const { diplomas, isLoading, fetchDiplomas } = useDiplomaStore();

  const [stats, setStats] = useState<AdminStats | null>(null);
  const [uniStats, setUniStats] = useState<UniversityStats | null>(null);

  const isAdmin = user?.role === "SUPER_ADMIN" || user?.role === "MINISTRY";

  useEffect(() => {
    fetchDiplomas(1);
  }, [fetchDiplomas]);

  useEffect(() => {
    if (isAdmin) {
      get<ApiResponse<AdminStats>>("/stats/admin")
        .then((r) => setStats(r.data))
        .catch(() => {});
    } else if (user?.university_id) {
      get<ApiResponse<UniversityStats>>(`/stats/university/${user.university_id}`)
        .then((r) => setUniStats(r.data))
        .catch(() => {});
    }
  }, [isAdmin, user?.university_id]);

  const totalDiplomas = stats?.total_diplomas ?? uniStats?.total_diplomas ?? 0;
  const activeDiplomas = stats?.diplomas_by_status?.active ?? uniStats?.diplomas_by_status?.active ?? 0;
  const revokedDiplomas = stats?.diplomas_by_status?.revoked ?? uniStats?.diplomas_by_status?.revoked ?? 0;
  const todayChecks = stats?.verifications?.total_checks ?? 0;

  return (
    <div className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatsCard title="Jami diplomlar" value={totalDiplomas} icon={FileCheck} color="blue" />
        <StatsCard title="Faol diplomlar" value={activeDiplomas} icon={CheckCircle2} color="green" />
        <StatsCard title="Bekor qilinganlar" value={revokedDiplomas} icon={XCircle} color="red" />
        <StatsCard title="Bugungi tekshiruvlar" value={todayChecks} icon={Search} color="amber" />
      </div>

      <div className="rounded-xl border border-gray-200 bg-white p-6">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-gray-900">So'nggi diplomlar</h2>
          <button
            onClick={() => navigate("/dashboard/diplomas")}
            className="text-sm font-medium text-primary-700 hover:underline"
          >
            Barchasini ko'rish
          </button>
        </div>
        <DiplomaTable diplomas={diplomas.slice(0, 5)} isLoading={isLoading} />
      </div>
    </div>
  );
}
