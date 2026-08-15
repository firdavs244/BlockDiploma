import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { MemoryRouter } from "react-router-dom";
import LoginPage from "../../pages/LoginPage";

const mockNavigate = vi.fn();

vi.mock("react-router-dom", async () => {
  const actual = await vi.importActual("react-router-dom");
  return {
    ...actual,
    useNavigate: () => mockNavigate,
  };
});

vi.mock("../../store/auth", () => ({
  useAuthStore: (selector?: (state: unknown) => unknown) => {
    const state = {
      isAuthenticated: false,
      user: null,
      isLoading: false,
      error: null,
      login: vi.fn(),
      clearError: vi.fn(),
    };
    if (typeof selector === "function") return selector(state);
    return state;
  },
}));

function renderPage() {
  return render(
    <MemoryRouter>
      <LoginPage />
    </MemoryRouter>,
  );
}

describe("LoginPage", () => {
  it("renders login heading", () => {
    renderPage();
    expect(screen.getByText("Tizimga kirish")).toBeInTheDocument();
  });

  it("renders staff-only note", () => {
    renderPage();
    expect(screen.getByText(/universitet xodimlari/i)).toBeInTheDocument();
  });
});
