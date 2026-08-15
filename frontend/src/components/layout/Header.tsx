import { useState, useRef, useEffect } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { Shield, Search, LayoutDashboard, Menu, X, LogOut, ChevronDown, Globe } from "lucide-react";
import { useAuthStore } from "../../store/auth";
import { Badge } from "../ui/Badge";
import { Button } from "../ui/Button";
import { roleLabel } from "../../utils/format";
import { useTranslation, localeLabels, type Locale } from "../../i18n";

const locales: Locale[] = ["uz", "ru", "en"];

export function Header() {
  const { t, locale, setLocale } = useTranslation();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const [langMenuOpen, setLangMenuOpen] = useState(false);
  const langRef = useRef<HTMLDivElement>(null);
  const location = useLocation();
  const navigate = useNavigate();
  const { isAuthenticated, user, logout } = useAuthStore();

  useEffect(() => {
    function handleClick(e: MouseEvent) {
      if (langRef.current && !langRef.current.contains(e.target as Node)) {
        setLangMenuOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClick);
    return () => document.removeEventListener("mousedown", handleClick);
  }, []);

  const handleLogout = () => {
    logout();
    setUserMenuOpen(false);
    navigate("/");
  };

  const closeMobile = () => setMobileMenuOpen(false);

  return (
    <header className="sticky top-0 z-40 border-b border-gray-200 bg-white/95 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
        <Link to="/" className="flex items-center gap-2">
          <Shield className="h-8 w-8 text-primary-700" />
          <span className="text-xl font-bold text-primary-700">BlockDiploma</span>
        </Link>

        <nav className="hidden items-center gap-1 md:flex">
          <Link
            to="/verify"
            className={`flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
              location.pathname.startsWith("/verify")
                ? "bg-primary-50 text-primary-700"
                : "text-gray-600 hover:bg-gray-50 hover:text-gray-900"
            }`}
          >
            <Search className="h-4 w-4" />
            {t("nav.verify")}
          </Link>
          {isAuthenticated && (
            <Link
              to="/dashboard"
              className={`flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
                location.pathname.startsWith("/dashboard")
                  ? "bg-primary-50 text-primary-700"
                  : "text-gray-600 hover:bg-gray-50 hover:text-gray-900"
              }`}
            >
              <LayoutDashboard className="h-4 w-4" />
              {t("nav.dashboard")}
            </Link>
          )}
        </nav>

        <div className="hidden items-center gap-3 md:flex">
          <div className="relative" ref={langRef}>
            <button
              onClick={() => setLangMenuOpen(!langMenuOpen)}
              className="flex items-center gap-1.5 rounded-lg px-2.5 py-2 text-sm font-medium text-gray-600 hover:bg-gray-50"
            >
              <Globe className="h-4 w-4" />
              {localeLabels[locale]}
            </button>
            {langMenuOpen && (
              <div className="absolute right-0 mt-1 w-36 rounded-lg border border-gray-200 bg-white py-1 shadow-lg">
                {locales.map((l) => (
                  <button
                    key={l}
                    onClick={() => { setLocale(l); setLangMenuOpen(false); }}
                    className={`flex w-full items-center px-4 py-2 text-sm ${
                      l === locale ? "bg-primary-50 font-medium text-primary-700" : "text-gray-700 hover:bg-gray-50"
                    }`}
                  >
                    {localeLabels[l]}
                  </button>
                ))}
              </div>
            )}
          </div>
          {!isAuthenticated ? (
            <Link to="/login">
              <Button variant="primary" size="sm">
                {t("nav.login")}
              </Button>
            </Link>
          ) : (
            <div className="relative">
              <button
                onClick={() => setUserMenuOpen(!userMenuOpen)}
                className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
              >
                <span>{user?.full_name}</span>
                <Badge variant="info">{user ? roleLabel(user.role) : ""}</Badge>
                <ChevronDown className="h-4 w-4" />
              </button>
              {userMenuOpen && (
                <div className="absolute right-0 mt-1 w-48 rounded-lg border border-gray-200 bg-white py-1 shadow-lg">
                  <button
                    onClick={handleLogout}
                    className="flex w-full items-center gap-2 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50"
                  >
                    <LogOut className="h-4 w-4" />
                    {t("nav.logout")}
                  </button>
                </div>
              )}
            </div>
          )}
        </div>

        <button
          className="rounded-lg p-2 text-gray-600 hover:bg-gray-100 md:hidden"
          onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          aria-label="Toggle menu"
        >
          {mobileMenuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
        </button>
      </div>

      {mobileMenuOpen && (
        <div className="border-t border-gray-200 bg-white md:hidden">
          <nav className="space-y-1 px-4 py-3">
            <Link
              to="/verify"
              onClick={closeMobile}
              className={`flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium ${
                location.pathname.startsWith("/verify")
                  ? "bg-primary-50 text-primary-700"
                  : "text-gray-600 hover:bg-gray-50"
              }`}
            >
              <Search className="h-4 w-4" />
              {t("nav.verify")}
            </Link>
            {isAuthenticated && (
              <Link
                to="/dashboard"
                onClick={closeMobile}
                className={`flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium ${
                  location.pathname.startsWith("/dashboard")
                    ? "bg-primary-50 text-primary-700"
                    : "text-gray-600 hover:bg-gray-50"
                }`}
              >
                <LayoutDashboard className="h-4 w-4" />
                {t("nav.dashboard")}
              </Link>
            )}
            <div className="my-2 border-t border-gray-100" />
            {!isAuthenticated ? (
              <Link
                to="/login"
                onClick={closeMobile}
                className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium text-primary-700"
              >
                {t("nav.login")}
              </Link>
            ) : (
              <>
                <div className="px-3 py-2 text-sm text-gray-500">
                  {user?.full_name}
                </div>
                <button
                  onClick={() => { handleLogout(); closeMobile(); }}
                  className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium text-red-600 hover:bg-red-50"
                >
                  <LogOut className="h-4 w-4" />
                  {t("nav.logout")}
                </button>
              </>
            )}
          </nav>
        </div>
      )}
    </header>
  );
}
