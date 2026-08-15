import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { MemoryRouter } from "react-router-dom";
import DiplomasPage from "../../pages/dashboard/DiplomasPage";

vi.mock("../../store/diploma", () => ({
  useDiplomaStore: (selector?: (state: unknown) => unknown) => {
    const state = {
      diplomas: [
        {
          id: "d1",
          diploma_number: "DIP-001",
          student_full_name: "Test Student",
          specialty_name: "IT",
          degree: "BACHELOR",
          status: "ACTIVE",
          issue_date: "2024-06-15",
        },
      ],
      isLoading: false,
      pagination: { page: 1, size: 20, total: 1, pages: 1 },
      filters: { status: "", search: "" },
      fetchDiplomas: vi.fn(),
      setFilter: vi.fn(),
    };
    if (typeof selector === "function") return selector(state);
    return state;
  },
}));

vi.mock("../../hooks/useDocumentTitle", () => ({
  useDocumentTitle: vi.fn(),
}));

vi.mock("../../hooks/useDebounce", () => ({
  useDebounce: (value: string) => value,
}));

vi.mock("../../store/auth", () => ({
  useAuthStore: (selector?: (state: unknown) => unknown) => {
    const state = { user: { role: "UNIVERSITY_ADMIN" } };
    if (typeof selector === "function") return selector(state);
    return state;
  },
}));

function renderPage() {
  return render(
    <MemoryRouter>
      <DiplomasPage />
    </MemoryRouter>
  );
}

describe("DiplomasPage", () => {
  it("renders diploma table with data", () => {
    renderPage();
    expect(screen.getByText("DIP-001")).toBeInTheDocument();
    expect(screen.getByText("Test Student")).toBeInTheDocument();
  });

  it("renders filter section", () => {
    renderPage();
    expect(screen.getByPlaceholderText(/Qidirish/i)).toBeInTheDocument();
  });

  it("renders status filter", () => {
    renderPage();
    const selects = screen.getAllByRole("combobox");
    expect(selects.length).toBeGreaterThanOrEqual(1);
  });

  it("renders create diploma button for admin", () => {
    renderPage();
    expect(screen.getByText("Diplom chiqarish")).toBeInTheDocument();
  });
});
