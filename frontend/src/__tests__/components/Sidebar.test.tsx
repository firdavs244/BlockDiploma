import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { MemoryRouter } from "react-router-dom";
import { Sidebar } from "../../components/dashboard/Sidebar";

const mockLogout = vi.fn();
const mockNavigate = vi.fn();

vi.mock("react-router-dom", async () => {
  const actual = await vi.importActual<typeof import("react-router-dom")>("react-router-dom");
  return { ...actual, useNavigate: () => mockNavigate };
});

let mockUser = {
  id: "1",
  email: "admin@test.uz",
  full_name: "Admin User",
  role: "SUPER_ADMIN" as const,
  university_id: null,
  university_name: null,
  is_active: true,
};

vi.mock("../../store/auth", () => ({
  useAuthStore: () => ({
    user: mockUser,
    logout: mockLogout,
  }),
}));

describe("Sidebar", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mockUser = {
      id: "1",
      email: "admin@test.uz",
      full_name: "Admin User",
      role: "SUPER_ADMIN",
      university_id: null,
      university_name: null,
      is_active: true,
    };
    Object.defineProperty(window, "matchMedia", {
      writable: true,
      value: vi.fn().mockReturnValue({ matches: true }),
    });
  });

  it("renders BlockDiploma brand", () => {
    render(
      <MemoryRouter>
        <Sidebar isOpen={true} onClose={vi.fn()} />
      </MemoryRouter>
    );
    expect(screen.getByText("BlockDiploma")).toBeInTheDocument();
  });

  it("renders common nav items", () => {
    render(
      <MemoryRouter>
        <Sidebar isOpen={true} onClose={vi.fn()} />
      </MemoryRouter>
    );
    expect(screen.getByText("Dashboard")).toBeInTheDocument();
    expect(screen.getByText("Diplomlar")).toBeInTheDocument();
  });

  it("renders admin items for SUPER_ADMIN", () => {
    render(
      <MemoryRouter>
        <Sidebar isOpen={true} onClose={vi.fn()} />
      </MemoryRouter>
    );
    expect(screen.getByText("Universitetlar")).toBeInTheDocument();
    expect(screen.getByText("Foydalanuvchilar")).toBeInTheDocument();
    expect(screen.getByText("Audit log")).toBeInTheDocument();
  });

  it("renders user initials", () => {
    render(
      <MemoryRouter>
        <Sidebar isOpen={true} onClose={vi.fn()} />
      </MemoryRouter>
    );
    expect(screen.getByText("AU")).toBeInTheDocument();
  });

  it("renders user full name", () => {
    render(
      <MemoryRouter>
        <Sidebar isOpen={true} onClose={vi.fn()} />
      </MemoryRouter>
    );
    expect(screen.getByText("Admin User")).toBeInTheDocument();
  });

  it("calls logout and navigate on Chiqish click", () => {
    render(
      <MemoryRouter>
        <Sidebar isOpen={true} onClose={vi.fn()} />
      </MemoryRouter>
    );
    fireEvent.click(screen.getByText("Chiqish"));
    expect(mockLogout).toHaveBeenCalledOnce();
    expect(mockNavigate).toHaveBeenCalledWith("/");
  });
});
