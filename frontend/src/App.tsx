import { lazy, Suspense, useEffect } from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { RootLayout } from "./components/layout/RootLayout";
import { DashboardLayout } from "./components/dashboard/DashboardLayout";
import { ProtectedRoute } from "./components/auth/ProtectedRoute";
import { Spinner } from "./components/ui/Spinner";
import { useAuthStore } from "./store/auth";
import HomePage from "./pages/HomePage";
import VerifyPage from "./pages/VerifyPage";
import LoginPage from "./pages/LoginPage";
import NotFoundPage from "./pages/NotFoundPage";

const DashboardPage = lazy(() => import("./pages/dashboard/DashboardPage"));
const DiplomasPage = lazy(() => import("./pages/dashboard/DiplomasPage"));
const DiplomaCreatePage = lazy(() => import("./pages/dashboard/DiplomaCreatePage"));
const DiplomaDetailPage = lazy(() => import("./pages/dashboard/DiplomaDetailPage"));
const UniversityPage = lazy(() => import("./pages/dashboard/UniversityPage"));
const UniversitiesPage = lazy(() => import("./pages/dashboard/UniversitiesPage"));
const UsersPage = lazy(() => import("./pages/dashboard/UsersPage"));
const AuditLogPage = lazy(() => import("./pages/dashboard/AuditLogPage"));
const SettingsPage = lazy(() => import("./pages/dashboard/SettingsPage"));

function LazyFallback() {
  return (
    <div className="flex items-center justify-center py-20">
      <Spinner size="lg" />
    </div>
  );
}

function AppRoutes() {
  const initialize = useAuthStore((s) => s.initialize);

  useEffect(() => {
    initialize();
  }, [initialize]);

  return (
    <Routes>
      <Route element={<RootLayout />}>
        <Route path="/" element={<HomePage />} />
        <Route path="/verify" element={<VerifyPage />} />
        <Route path="/login" element={<LoginPage />} />
      </Route>

      <Route element={<ProtectedRoute />}>
        <Route element={<DashboardLayout />}>
          <Route
            path="/dashboard"
            element={
              <Suspense fallback={<LazyFallback />}>
                <DashboardPage />
              </Suspense>
            }
          />
          <Route
            path="/dashboard/diplomas"
            element={
              <Suspense fallback={<LazyFallback />}>
                <DiplomasPage />
              </Suspense>
            }
          />
          <Route
            path="/dashboard/diplomas/create"
            element={
              <Suspense fallback={<LazyFallback />}>
                <DiplomaCreatePage />
              </Suspense>
            }
          />
          <Route
            path="/dashboard/diplomas/:id"
            element={
              <Suspense fallback={<LazyFallback />}>
                <DiplomaDetailPage />
              </Suspense>
            }
          />
          <Route
            path="/dashboard/university"
            element={
              <Suspense fallback={<LazyFallback />}>
                <UniversityPage />
              </Suspense>
            }
          />
          <Route
            path="/dashboard/universities"
            element={
              <Suspense fallback={<LazyFallback />}>
                <UniversitiesPage />
              </Suspense>
            }
          />
          <Route
            path="/dashboard/users"
            element={
              <Suspense fallback={<LazyFallback />}>
                <UsersPage />
              </Suspense>
            }
          />
          <Route
            path="/dashboard/audit-log"
            element={
              <Suspense fallback={<LazyFallback />}>
                <AuditLogPage />
              </Suspense>
            }
          />
          <Route
            path="/dashboard/settings"
            element={
              <Suspense fallback={<LazyFallback />}>
                <SettingsPage />
              </Suspense>
            }
          />
        </Route>
      </Route>

      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}

export function App() {
  return (
    <BrowserRouter>
      <AppRoutes />
    </BrowserRouter>
  );
}
