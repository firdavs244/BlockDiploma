import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { MemoryRouter } from "react-router-dom";
import { Header } from "../../components/layout/Header";

let mockIsAuthenticated = false;
let mockUser: { full_name: string; role: string } | null = null;
const mockLogout = vi.fn();

vi.mock("../../store/auth", () => ({
  useAuthStore: () => ({
    isAuthenticated: mockIsAuthenticated,
    user: mockUser,
    logout: mockLogout,
  }),
}));

function renderHeader() {
  return render(
    <MemoryRouter>
      <Header />
    </MemoryRouter>,
  );
}

describe("Header", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mockIsAuthenticated = false;
    mockUser = null;
  });

  it("renders BlockDiploma logo", () => {
    renderHeader();
    expect(screen.getByText("BlockDiploma")).toBeInTheDocument();
  });

  it("shows Kirish button when not authenticated", () => {
    renderHeader();
    expect(screen.getByText("Kirish")).toBeInTheDocument();
  });

  it("shows user name when authenticated", () => {
    mockIsAuthenticated = true;
    mockUser = { full_name: "Test User", role: "UNIVERSITY_ADMIN" };
    renderHeader();
    expect(screen.getByText("Test User")).toBeInTheDocument();
  });

  it("shows Tekshirish nav link", () => {
    renderHeader();
    const links = screen.getAllByText("Tekshirish");
    expect(links.length).toBeGreaterThanOrEqual(1);
  });

  it("toggles mobile menu", () => {
    renderHeader();
    const menuButton = screen.getByLabelText("Toggle menu");
    fireEvent.click(menuButton);
    const mobileLinks = screen.getAllByText("Tekshirish");
    expect(mobileLinks.length).toBeGreaterThanOrEqual(2);
  });
});
