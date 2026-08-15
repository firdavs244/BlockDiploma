import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { LoginForm } from "../../components/auth/LoginForm";

const mockLogin = vi.fn();
const mockClearError = vi.fn();
let mockError: string | null = null;
let mockIsLoading = false;

vi.mock("../../store/auth", () => ({
  useAuthStore: () => ({
    login: mockLogin,
    isLoading: mockIsLoading,
    error: mockError,
    clearError: mockClearError,
  }),
}));

describe("LoginForm", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mockError = null;
    mockIsLoading = false;
  });

  it("renders email and password fields", () => {
    render(<LoginForm />);
    expect(screen.getByPlaceholderText(/email/i)).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/parol/i)).toBeInTheDocument();
  });

  it("shows validation error for empty email", () => {
    render(<LoginForm />);
    fireEvent.click(screen.getByRole("button", { name: /kirish/i }));
    expect(screen.getByText("Email kiriting")).toBeInTheDocument();
  });

  it("does not call login with invalid email", () => {
    render(<LoginForm />);
    fireEvent.change(screen.getByPlaceholderText(/email/i), { target: { value: "notanemail" } });
    fireEvent.change(screen.getByPlaceholderText(/parol/i), { target: { value: "password123" } });
    fireEvent.click(screen.getByRole("button", { name: /kirish/i }));
    expect(mockLogin).not.toHaveBeenCalled();
  });

  it("shows validation error for short password", () => {
    render(<LoginForm />);
    fireEvent.change(screen.getByPlaceholderText(/email/i), { target: { value: "test@test.uz" } });
    fireEvent.change(screen.getByPlaceholderText(/parol/i), { target: { value: "abc" } });
    fireEvent.click(screen.getByRole("button", { name: /kirish/i }));
    expect(screen.getByText(/kamida 6 belgi/)).toBeInTheDocument();
  });

  it("calls login with valid credentials", () => {
    render(<LoginForm />);
    fireEvent.change(screen.getByPlaceholderText(/email/i), { target: { value: "admin@test.uz" } });
    fireEvent.change(screen.getByPlaceholderText(/parol/i), { target: { value: "password123" } });
    fireEvent.click(screen.getByRole("button", { name: /kirish/i }));
    expect(mockLogin).toHaveBeenCalledWith("admin@test.uz", "password123");
  });

  it("toggles password visibility", () => {
    render(<LoginForm />);
    const passwordInput = screen.getByPlaceholderText(/parol/i);
    expect(passwordInput).toHaveAttribute("type", "password");

    const toggleButtons = screen.getAllByRole("button");
    const eyeButton = toggleButtons.find((btn) => btn.getAttribute("tabindex") === "-1");
    if (eyeButton) {
      fireEvent.click(eyeButton);
      expect(passwordInput).toHaveAttribute("type", "text");
    }
  });
});
