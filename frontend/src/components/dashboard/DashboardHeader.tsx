import { Menu } from "lucide-react";
import { useLocation } from "react-router-dom";
import { useAuthStore } from "../../store/auth";
import { Badge } from "../ui/Badge";
import { roleLabel } from "../../utils/format";

interface DashboardHeaderProps {
  onMenuToggle: () => void;
}

const pageTitles: Record<string, string> = {
  "/dashboard": "Dashboard",
  "/dashboard/diplomas": "Diplomlar",
  "/dashboard/diplomas/create": "Diplom chiqarish",
  "/dashboard/university": "Universitet",
  "/dashboard/universities": "Universitetlar",
  "/dashboard/users": "Foydalanuvchilar",
  "/dashboard/audit": "Audit log",
};

export function DashboardHeader({ onMenuToggle }: DashboardHeaderProps) {
  const location = useLocation();
  const user = useAuthStore((s) => s.user);

  const pathKey = Object.keys(pageTitles)
    .sort((a, b) => b.length - a.length)
    .find((key) => location.pathname.startsWith(key));
  const title = pathKey ? pageTitles[pathKey] : "Dashboard";

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-gray-200 bg-white px-4 sm:px-6">
      <div className="flex items-center gap-3">
        <button
          onClick={onMenuToggle}
          className="rounded-lg p-2 text-gray-600 hover:bg-gray-100 lg:hidden"
          aria-label="Menyuni ochish"
        >
          <Menu className="h-5 w-5" />
        </button>
        <h1 className="text-lg font-semibold text-gray-900">{title}</h1>
      </div>
      <div className="flex items-center gap-3">
        <span className="hidden text-sm text-gray-600 sm:block">{user?.full_name}</span>
        {user && <Badge variant="info">{roleLabel(user.role)}</Badge>}
      </div>
    </header>
  );
}
