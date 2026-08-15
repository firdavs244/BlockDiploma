import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { App } from "../App";

vi.mock("../store/auth", () => ({
  useAuthStore: (selector?: (state: unknown) => unknown) => {
    const state = {
      isAuthenticated: false,
      user: null,
      isLoading: false,
      error: null,
      login: vi.fn(),
      logout: vi.fn(),
      initialize: vi.fn(),
      loadProfile: vi.fn(),
      clearError: vi.fn(),
    };
    if (typeof selector === "function") return selector(state);
    return state;
  },
}));

vi.mock("../api/stats", () => ({
  getPublicStats: vi.fn().mockResolvedValue({
    total_diplomas: 100,
    total_universities: 10,
    total_verifications_today: 50,
  }),
}));

describe("App", () => {
  it("renders without crashing", () => {
    render(<App />);
    expect(document.body).toBeTruthy();
  });

  it("renders hero section heading", () => {
    render(<App />);
    expect(
      screen.getByText("Diplomlarni bir soniyada tekshiring"),
    ).toBeInTheDocument();
  });

  it("renders BlockDiploma logo text", () => {
    render(<App />);
    const elements = screen.getAllByText("BlockDiploma");
    expect(elements.length).toBeGreaterThanOrEqual(1);
  });

  it("has navigation with Tekshirish link", () => {
    render(<App />);
    const links = screen.getAllByText("Tekshirish");
    expect(links.length).toBeGreaterThanOrEqual(1);
  });
});
