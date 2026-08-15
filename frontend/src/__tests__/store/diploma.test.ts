import { describe, it, expect, vi, beforeEach } from "vitest";
import { useDiplomaStore } from "../../store/diploma";

vi.mock("../../api/diplomas", () => ({
  listDiplomas: vi.fn().mockResolvedValue({
    data: [
      {
        id: "d1",
        diploma_number: "DIP-001",
        student_full_name: "Test Student",
        status: "ACTIVE",
      },
    ],
    meta: { page: 1, size: 20, total: 1, pages: 1 },
  }),
  getDiploma: vi.fn().mockResolvedValue({
    id: "d1",
    diploma_number: "DIP-001",
    student_full_name: "Test Student",
    status: "ACTIVE",
  }),
  createDiploma: vi.fn().mockResolvedValue({
    id: "d2",
    diploma_number: "DIP-002",
    student_full_name: "New Student",
    status: "PENDING",
  }),
  updateDiploma: vi.fn().mockResolvedValue({
    id: "d1",
    diploma_number: "DIP-001",
    student_full_name: "Updated Student",
    status: "ACTIVE",
  }),
  revokeDiploma: vi.fn().mockResolvedValue({
    id: "d1",
    diploma_number: "DIP-001",
    status: "REVOKED",
  }),
}));

describe("useDiplomaStore", () => {
  beforeEach(() => {
    useDiplomaStore.setState({
      diplomas: [],
      currentDiploma: null,
      pagination: null,
      isLoading: false,
      error: null,
      filters: { status: "", search: "" },
    });
  });

  it("has correct initial state", () => {
    const state = useDiplomaStore.getState();
    expect(state.diplomas).toEqual([]);
    expect(state.currentDiploma).toBeNull();
    expect(state.isLoading).toBe(false);
    expect(state.error).toBeNull();
  });

  it("sets filter", () => {
    useDiplomaStore.getState().setFilter("status", "ACTIVE");
    expect(useDiplomaStore.getState().filters.status).toBe("ACTIVE");
  });

  it("sets search filter", () => {
    useDiplomaStore.getState().setFilter("search", "test");
    expect(useDiplomaStore.getState().filters.search).toBe("test");
  });

  it("clears filters", () => {
    useDiplomaStore.getState().setFilter("status", "ACTIVE");
    useDiplomaStore.getState().setFilter("search", "test");
    useDiplomaStore.getState().clearFilters();
    const { filters } = useDiplomaStore.getState();
    expect(filters.status).toBe("");
    expect(filters.search).toBe("");
  });

  it("clears error", () => {
    useDiplomaStore.setState({ error: "Some error" });
    useDiplomaStore.getState().clearError();
    expect(useDiplomaStore.getState().error).toBeNull();
  });

  it("fetchDiplomas updates state", async () => {
    await useDiplomaStore.getState().fetchDiplomas(1);
    const state = useDiplomaStore.getState();
    expect(state.diplomas).toHaveLength(1);
    expect(state.diplomas[0].diploma_number).toBe("DIP-001");
    expect(state.pagination).toEqual({ page: 1, size: 20, total: 1, pages: 1 });
  });

  it("fetchDiploma sets currentDiploma", async () => {
    await useDiplomaStore.getState().fetchDiploma("d1");
    expect(useDiplomaStore.getState().currentDiploma).toBeTruthy();
    expect(useDiplomaStore.getState().currentDiploma?.diploma_number).toBe("DIP-001");
  });

  it("createDiploma adds to list", async () => {
    useDiplomaStore.setState({
      diplomas: [
        {
          id: "d1",
          diploma_number: "DIP-001",
          student_full_name: "Existing",
          status: "ACTIVE",
        } as never,
      ],
    });
    await useDiplomaStore.getState().createDiploma({
      diploma_number: "DIP-002",
      student_full_name: "New Student",
      degree: "BACHELOR",
      education_form: "KUNDUZGI",
      graduation_year: 2024,
    });
    expect(useDiplomaStore.getState().diplomas).toHaveLength(2);
  });

  it("isLoading is set during fetch", async () => {
    const promise = useDiplomaStore.getState().fetchDiplomas(1);
    expect(useDiplomaStore.getState().isLoading).toBe(true);
    await promise;
    expect(useDiplomaStore.getState().isLoading).toBe(false);
  });
});
