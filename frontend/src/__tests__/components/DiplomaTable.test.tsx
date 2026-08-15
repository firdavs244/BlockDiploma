import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { MemoryRouter } from "react-router-dom";
import { DiplomaTable } from "../../components/diplomas/DiplomaTable";
import type { Diploma } from "../../types";

vi.mock("react-router-dom", async () => {
  const actual = await vi.importActual<typeof import("react-router-dom")>("react-router-dom");
  return { ...actual, useNavigate: () => vi.fn() };
});

const mockDiplomas: Diploma[] = [
  {
    id: "d1",
    diploma_number: "DIP-2024-001",
    diploma_serial: null,
    university_id: "u1",
    registered_by_id: "user1",
    student_full_name: "Aliyev Behruz",
    student_full_name_en: null,
    student_pin: null,
    faculty: null,
    speciality: null,
    specialization_name: "Informatika",
    degree: "BACHELOR",
    education_form: "KUNDUZGI",
    gpa: "3.5",
    graduation_year: 2024,
    status: "ACTIVE",
    blockchain_diploma_hash: null,
    blockchain_tx_hash: "0xabc",
    ipfs_hash: null,
    revocation_reason: null,
    created_at: "2024-06-15T10:00:00Z",
    updated_at: null,
  },
  {
    id: "d2",
    diploma_number: "DIP-2024-002",
    diploma_serial: null,
    university_id: "u1",
    registered_by_id: "user1",
    student_full_name: "Karimova Nigora",
    student_full_name_en: null,
    student_pin: null,
    faculty: null,
    speciality: null,
    specialization_name: "Matematika",
    degree: "MASTER",
    education_form: "SIRTQI",
    gpa: "4.8",
    graduation_year: 2024,
    status: "REVOKED",
    blockchain_diploma_hash: null,
    blockchain_tx_hash: "0xdef",
    ipfs_hash: null,
    revocation_reason: null,
    created_at: "2024-06-15T11:00:00Z",
    updated_at: null,
  },
];

describe("DiplomaTable", () => {
  it("renders table headers", () => {
    render(
      <MemoryRouter>
        <DiplomaTable diplomas={mockDiplomas} isLoading={false} />
      </MemoryRouter>
    );
    expect(screen.getByText("Diplom raqami")).toBeInTheDocument();
    expect(screen.getByText("Talaba")).toBeInTheDocument();
    expect(screen.getByText("Holat")).toBeInTheDocument();
  });

  it("renders diploma rows", () => {
    render(
      <MemoryRouter>
        <DiplomaTable diplomas={mockDiplomas} isLoading={false} />
      </MemoryRouter>
    );
    expect(screen.getByText("DIP-2024-001")).toBeInTheDocument();
    expect(screen.getByText("Aliyev Behruz")).toBeInTheDocument();
    expect(screen.getByText("Karimova Nigora")).toBeInTheDocument();
  });

  it("shows loading state", () => {
    render(
      <MemoryRouter>
        <DiplomaTable diplomas={[]} isLoading={true} />
      </MemoryRouter>
    );
    expect(screen.getByRole("status")).toBeInTheDocument();
  });

  it("shows empty state when no diplomas", () => {
    render(
      <MemoryRouter>
        <DiplomaTable diplomas={[]} isLoading={false} />
      </MemoryRouter>
    );
    expect(screen.getByText("Diplomlar topilmadi")).toBeInTheDocument();
  });

  it("shows status badges", () => {
    render(
      <MemoryRouter>
        <DiplomaTable diplomas={mockDiplomas} isLoading={false} />
      </MemoryRouter>
    );
    expect(screen.getByText("Faol")).toBeInTheDocument();
    expect(screen.getByText("Bekor qilingan")).toBeInTheDocument();
  });

  it("renders correct number of rows", () => {
    render(
      <MemoryRouter>
        <DiplomaTable diplomas={mockDiplomas} isLoading={false} />
      </MemoryRouter>
    );
    const rows = screen.getAllByRole("row");
    // 1 header + 2 data rows
    expect(rows.length).toBe(3);
  });
});
