import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { MemoryRouter } from "react-router-dom";
import DashboardPage from "../../pages/dashboard/DashboardPage";

vi.mock("../../store/auth", () => ({
  useAuthStore: (selector?: (state: unknown) => unknown) => {
    const state = {
      user: { id: "1", full_name: "Test User", role: "SUPER_ADMIN", university_id: null },
      isAuthenticated: true,
    };
    if (typeof selector === "function") return selector(state);
    return state;
  },
}));

vi.mock("../../store/diploma", () => ({
  useDiplomaStore: (selector?: (state: unknown) => unknown) => {
    const state = {
      diplomas: [],
      isLoading: false,
      fetchDiplomas: vi.fn(),
    };
    if (typeof selector === "function") return selector(state);
    return state;
  },
}));

vi.mock("../../api/client", () => ({
  get: vi.fn().mockResolvedValue({ data: { total_diplomas: 42, diplomas_by_status: { active: 30, revoked: 2 }, verifications: { total_checks: 15 } } }),
}));

vi.mock("../../hooks/useDocumentTitle", () => ({
  useDocumentTitle: vi.fn(),
}));

vi.mock("../../components/diplomas/DiplomaTable", () => ({
  DiplomaTable: () => <div data-testid="diploma-table">Table</div>,
}));

function renderPage() {
  return render(
    <MemoryRouter>
      <DashboardPage />
    </MemoryRouter>
  );
}

describe("DashboardPage", () => {
  it("renders stats cards", () => {
    renderPage();
    expect(screen.getByText("Jami diplomlar")).toBeInTheDocument();
    expect(screen.getByText("Faol diplomlar")).toBeInTheDocument();
    expect(screen.getByText("Bekor qilinganlar")).toBeInTheDocument();
    expect(screen.getByText("Bugungi tekshiruvlar")).toBeInTheDocument();
  });

  it("renders recent diplomas section", () => {
    renderPage();
    expect(screen.getByText("So'nggi diplomlar")).toBeInTheDocument();
  });

  it("renders view all link", () => {
    renderPage();
    expect(screen.getByText("Barchasini ko'rish")).toBeInTheDocument();
  });

  it("renders diploma table", () => {
    renderPage();
    expect(screen.getByTestId("diploma-table")).toBeInTheDocument();
  });
});
