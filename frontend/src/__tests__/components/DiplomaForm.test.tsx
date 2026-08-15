import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { DiplomaForm } from "../../components/diplomas/DiplomaForm";

const mockSubmit = vi.fn();

describe("DiplomaForm", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders all main form fields", () => {
    render(<DiplomaForm onSubmit={mockSubmit} isLoading={false} />);
    expect(screen.getByLabelText(/Diplom raqami/i)).toBeInTheDocument();
    const nameFields = screen.getAllByLabelText(/ism/i);
    expect(nameFields.length).toBeGreaterThanOrEqual(1);
  });

  it("renders degree select", () => {
    render(<DiplomaForm onSubmit={mockSubmit} isLoading={false} />);
    expect(screen.getByLabelText(/Daraja/i)).toBeInTheDocument();
  });

  it("shows required field validation", () => {
    render(<DiplomaForm onSubmit={mockSubmit} isLoading={false} />);
    const submitBtn = screen.getByRole("button", { name: /Saqlash/i });
    fireEvent.click(submitBtn);
    expect(mockSubmit).not.toHaveBeenCalled();
  });

  it("renders cancel button when onCancel provided", () => {
    const onCancel = vi.fn();
    render(<DiplomaForm onSubmit={mockSubmit} isLoading={false} onCancel={onCancel} />);
    const cancelBtn = screen.getByRole("button", { name: /Bekor qilish/i });
    expect(cancelBtn).toBeInTheDocument();
    fireEvent.click(cancelBtn);
    expect(onCancel).toHaveBeenCalledOnce();
  });

  it("disables submit when loading", () => {
    render(<DiplomaForm onSubmit={mockSubmit} isLoading={true} />);
    const submitBtn = screen.getByRole("button", { name: /Saqlanmoqda/i });
    expect(submitBtn).toBeDisabled();
  });

  it("renders GPA field", () => {
    render(<DiplomaForm onSubmit={mockSubmit} isLoading={false} />);
    expect(screen.getByLabelText(/GPA/i)).toBeInTheDocument();
  });

  it("has education form select", () => {
    render(<DiplomaForm onSubmit={mockSubmit} isLoading={false} />);
    expect(screen.getByLabelText(/Ta.lim shakli/i)).toBeInTheDocument();
  });
});
