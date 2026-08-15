import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { MemoryRouter } from "react-router-dom";
import DiplomaCreatePage from "../../pages/dashboard/DiplomaCreatePage";

const mockNavigate = vi.fn();

vi.mock("react-router-dom", async () => {
  const actual = await vi.importActual<typeof import("react-router-dom")>("react-router-dom");
  return { ...actual, useNavigate: () => mockNavigate };
});

vi.mock("../../store/diploma", () => ({
  useDiplomaStore: (selector?: (state: unknown) => unknown) => {
    const state = {
      createDiploma: vi.fn().mockResolvedValue(undefined),
      isLoading: false,
    };
    if (typeof selector === "function") return selector(state);
    return state;
  },
}));

vi.mock("../../store/notification", () => ({
  useNotificationStore: (selector?: (state: unknown) => unknown) => {
    const state = {
      addNotification: vi.fn(),
      notifications: [],
      removeNotification: vi.fn(),
    };
    if (typeof selector === "function") return selector(state);
    return state;
  },
}));

vi.mock("../../hooks/useDocumentTitle", () => ({
  useDocumentTitle: vi.fn(),
}));

function renderPage() {
  return render(
    <MemoryRouter>
      <DiplomaCreatePage />
    </MemoryRouter>
  );
}

describe("DiplomaCreatePage", () => {
  it("renders page heading", () => {
    renderPage();
    expect(screen.getByText("Yangi diplom chiqarish")).toBeInTheDocument();
  });

  it("renders diploma form", () => {
    renderPage();
    expect(screen.getByLabelText(/Diplom raqami/i)).toBeInTheDocument();
    const nameFields = screen.getAllByLabelText(/ism/i);
    expect(nameFields.length).toBeGreaterThanOrEqual(1);
  });

  it("renders save button", () => {
    renderPage();
    expect(screen.getByRole("button", { name: /Saqlash/i })).toBeInTheDocument();
  });

  it("renders cancel button", () => {
    renderPage();
    expect(screen.getByRole("button", { name: /Bekor qilish/i })).toBeInTheDocument();
  });
});
