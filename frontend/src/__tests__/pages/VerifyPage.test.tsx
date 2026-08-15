import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { MemoryRouter } from "react-router-dom";
import VerifyPage from "../../pages/VerifyPage";

const mockVerifyByNumber = vi.fn();
const mockClearResult = vi.fn();

vi.mock("../../store/verification", () => ({
  useVerificationStore: () => ({
    verifyByNumber: mockVerifyByNumber,
    clearResult: mockClearResult,
    result: null,
    isLoading: false,
    error: null,
    clearError: vi.fn(),
    verifyByHash: vi.fn(),
  }),
}));

function renderPage(search = "") {
  return render(
    <MemoryRouter initialEntries={[`/verify${search}`]}>
      <VerifyPage />
    </MemoryRouter>,
  );
}

describe("VerifyPage", () => {
  it("renders page title", () => {
    renderPage();
    expect(screen.getByText("Diplomni tekshirish")).toBeInTheDocument();
  });

  it("renders page subtitle", () => {
    renderPage();
    expect(screen.getByText(/blockchain hash orqali/i)).toBeInTheDocument();
  });

  it("renders search form", () => {
    renderPage();
    expect(screen.getByPlaceholderText("AA 0012345")).toBeInTheDocument();
  });

  it("renders verification icon", () => {
    renderPage();
    const container = document.querySelector(".bg-primary-50");
    expect(container).toBeInTheDocument();
  });

  it("has gray background", () => {
    renderPage();
    const bgElement = document.querySelector(".bg-gray-50");
    expect(bgElement).toBeInTheDocument();
  });
});
