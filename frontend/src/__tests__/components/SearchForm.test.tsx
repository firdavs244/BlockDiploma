import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { MemoryRouter } from "react-router-dom";
import { SearchForm } from "../../components/verification/SearchForm";

const mockVerifyByNumber = vi.fn();
const mockVerifyByHash = vi.fn();
const mockClearError = vi.fn();

vi.mock("../../store/verification", () => ({
  useVerificationStore: () => ({
    verifyByNumber: mockVerifyByNumber,
    verifyByHash: mockVerifyByHash,
    isLoading: false,
    error: null,
    clearError: mockClearError,
  }),
}));

function renderForm(search = "") {
  return render(
    <MemoryRouter initialEntries={[`/verify${search}`]}>
      <SearchForm />
    </MemoryRouter>,
  );
}

describe("SearchForm", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders diploma number tab by default", () => {
    renderForm();
    const elements = screen.getAllByText("Diplom raqami");
    expect(elements.length).toBeGreaterThanOrEqual(1);
    expect(screen.getByPlaceholderText("AA 0012345")).toBeInTheDocument();
  });

  it("renders university code input on number tab", () => {
    renderForm();
    expect(screen.getByPlaceholderText("BUXDU")).toBeInTheDocument();
  });

  it("switches to hash tab", () => {
    renderForm();
    fireEvent.click(screen.getByText("Blockchain hash"));
    expect(screen.getByPlaceholderText("0x...")).toBeInTheDocument();
  });

  it("shows validation error for empty diploma number", () => {
    renderForm();
    fireEvent.click(screen.getByRole("button", { name: /tekshirish/i }));
    expect(screen.getByText("Diplom raqamini kiriting")).toBeInTheDocument();
  });

  it("shows validation error for invalid diploma format", () => {
    renderForm();
    const input = screen.getByPlaceholderText("AA 0012345");
    fireEvent.change(input, { target: { value: "invalid" } });
    fireEvent.click(screen.getByRole("button", { name: /tekshirish/i }));
    expect(screen.getByText(/Format: AA 0012345/)).toBeInTheDocument();
  });

  it("shows validation error for empty university code", () => {
    renderForm();
    const input = screen.getByPlaceholderText("AA 0012345");
    fireEvent.change(input, { target: { value: "AA 0012345" } });
    fireEvent.click(screen.getByRole("button", { name: /tekshirish/i }));
    expect(screen.getByText("Universitet kodini kiriting")).toBeInTheDocument();
  });

  it("calls verifyByNumber with valid inputs", () => {
    renderForm();
    const numberInput = screen.getByPlaceholderText("AA 0012345");
    const codeInput = screen.getByPlaceholderText("BUXDU");
    fireEvent.change(numberInput, { target: { value: "AA 0012345" } });
    fireEvent.change(codeInput, { target: { value: "buxdu" } });
    fireEvent.click(screen.getByRole("button", { name: /tekshirish/i }));
    expect(mockVerifyByNumber).toHaveBeenCalledWith("AA 0012345", "BUXDU");
  });

  it("shows validation error for invalid hash", () => {
    renderForm();
    fireEvent.click(screen.getByText("Blockchain hash"));
    const hashInput = screen.getByPlaceholderText("0x...");
    fireEvent.change(hashInput, { target: { value: "invalid" } });
    fireEvent.click(screen.getByRole("button", { name: /tekshirish/i }));
    expect(screen.getByText(/Format: 0x/)).toBeInTheDocument();
  });

  it("calls verifyByHash with valid hash", () => {
    renderForm();
    fireEvent.click(screen.getByText("Blockchain hash"));
    const hashInput = screen.getByPlaceholderText("0x...");
    const validHash = "0x" + "a".repeat(64);
    fireEvent.change(hashInput, { target: { value: validHash } });
    fireEvent.click(screen.getByRole("button", { name: /tekshirish/i }));
    expect(mockVerifyByHash).toHaveBeenCalledWith(validHash);
  });

  it("clears errors when switching tabs", () => {
    renderForm();
    fireEvent.click(screen.getByRole("button", { name: /tekshirish/i }));
    expect(screen.getByText("Diplom raqamini kiriting")).toBeInTheDocument();
    fireEvent.click(screen.getByText("Blockchain hash"));
    expect(screen.queryByText("Diplom raqamini kiriting")).not.toBeInTheDocument();
  });
});
