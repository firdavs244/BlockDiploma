import { NavLink, useNavigate } from "react-router-dom";
import {
  Shield,
  LayoutDashboard,
  FileText,
  Building2,
  Users,
  ClipboardList,
  LogOut,
  Settings,
} from "lucide-react";
import { useAuthStore } from "../../store/auth";
import { Badge } from "../ui/Badge";
import { roleLabel } from "../../utils/format";

interface SidebarProps {
  isOpen: boolean;
  onClose: () => void;
}

interface NavItem {
  to: string;
  label: string;
  icon: typeof LayoutDashboard;
}

export function Sidebar({ isOpen, onClose }: SidebarProps) {
  const { user, logout } = useAuthStore();
  const navigate = useNavigate();

  if (!isOpen && !window.matchMedia("(min-width: 1024px)").matches) return null;

  const commonItems: NavItem[] = [
    { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
    { to: "/dashboard/diplomas", label: "Diplomlar", icon: FileText },
    { to: "/dashboard/settings", label: "Sozlamalar", icon: Settings },
  ];

  const adminItems: NavItem[] = [];
  if (user?.role === "UNIVERSITY_ADMIN") {
    adminItems.push(
      { to: "/dashboard/university", label: "Universitet", icon: Building2 },
      { to: "/dashboard/users", label: "Foydalanuvchilar", icon: Users },
    );
  }
  if (user?.role === "MINISTRY" || user?.role === "SUPER_ADMIN") {
    adminItems.push(
      { to: "/dashboard/universities", label: "Universitetlar", icon: Building2 },
      { to: "/dashboard/users", label: "Foydalanuvchilar", icon: Users },
      { to: "/dashboard/audit-log", label: "Audit log", icon: ClipboardList },
    );
  }

  const handleLogout = () => {
    logout();
    navigate("/");
    onClose();
  };

  const initials = user?.full_name
    ? user.full_name
        .split(" ")
        .map((w) => w[0])
        .join("")
        .slice(0, 2)
        .toUpperCase()
    : "??";

  return (
    <aside className="flex h-screen w-[260px] flex-col border-r border-gray-200 bg-white">
      <div className="flex h-16 items-center gap-2 border-b border-gray-200 px-5">
        <Shield className="h-7 w-7 text-primary-700" />
        <span className="text-lg font-bold text-primary-700">BlockDiploma</span>
      </div>

      <nav className="flex-1 overflow-y-auto px-3 py-4">
        <ul className="space-y-1">
          {commonItems.map((item) => (
            <li key={item.to}>
              <NavLink
                to={item.to}
                end={item.to === "/dashboard"}
                onClick={onClose}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                    isActive
                      ? "bg-primary-700 text-white"
                      : "text-gray-600 hover:bg-gray-100 hover:text-gray-900"
                  }`
                }
              >
                <item.icon className="h-5 w-5" />
                {item.label}
              </NavLink>
            </li>
          ))}
        </ul>

        {adminItems.length > 0 && (
          <>
            <div className="my-3 border-t border-gray-100" />
            <ul className="space-y-1">
              {adminItems.map((item) => (
                <li key={item.to}>
                  <NavLink
                    to={item.to}
                    onClick={onClose}
                    className={({ isActive }) =>
                      `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                        isActive
                          ? "bg-primary-700 text-white"
                          : "text-gray-600 hover:bg-gray-100 hover:text-gray-900"
                      }`
                    }
                  >
                    <item.icon className="h-5 w-5" />
                    {item.label}
                  </NavLink>
                </li>
              ))}
            </ul>
          </>
        )}
      </nav>

      <div className="border-t border-gray-200 p-4">
        <div className="mb-3 flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-full bg-primary-100 text-sm font-semibold text-primary-700">
            {initials}
          </div>
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm font-medium text-gray-900">{user?.full_name}</p>
            <Badge variant="info">{user ? roleLabel(user.role) : ""}</Badge>
          </div>
        </div>
        <button
          onClick={handleLogout}
          className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium text-gray-600 transition-colors hover:bg-red-50 hover:text-red-600"
        >
          <LogOut className="h-4 w-4" />
          Chiqish
        </button>
      </div>
    </aside>
  );
}
