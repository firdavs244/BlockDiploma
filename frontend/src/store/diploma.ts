import { create } from "zustand";
import * as diplomaApi from "../api/diplomas";
import type {
  Degree,
  Diploma,
  DiplomaCreateRequest,
  DiplomaUpdateRequest,
  DiplomaStatus,
  PaginationMeta,
} from "../types";

interface DiplomaFilters {
  status: DiplomaStatus | "";
  search: string;
  degree: Degree | "";
  year: string;
}

interface DiplomaState {
  diplomas: Diploma[];
  currentDiploma: Diploma | null;
  pagination: PaginationMeta | null;
  isLoading: boolean;
  error: string | null;
  filters: DiplomaFilters;

  fetchDiplomas: (page?: number) => Promise<void>;
  fetchDiploma: (id: string) => Promise<void>;
  createDiploma: (data: DiplomaCreateRequest) => Promise<Diploma>;
  updateDiploma: (id: string, data: DiplomaUpdateRequest) => Promise<Diploma>;
  revokeDiploma: (id: string, reason: string) => Promise<void>;
  setFilter: (key: keyof DiplomaFilters, value: string) => void;
  clearFilters: () => void;
  clearError: () => void;
}

export const useDiplomaStore = create<DiplomaState>((set, get) => ({
  diplomas: [],
  currentDiploma: null,
  pagination: null,
  isLoading: false,
  error: null,
  filters: { status: "", search: "", degree: "", year: "" },

  fetchDiplomas: async (page = 1) => {
    set({ isLoading: true, error: null });
    try {
      const { filters } = get();
      const result = await diplomaApi.listDiplomas({
        page,
        size: 20,
        status: filters.status || undefined,
        search: filters.search || undefined,
        degree: filters.degree || undefined,
        year: filters.year ? Number(filters.year) : undefined,
      });
      set({ diplomas: result.data, pagination: result.meta, isLoading: false });
    } catch {
      set({ error: "Diplomlarni yuklashda xatolik", isLoading: false });
    }
  },

  fetchDiploma: async (id: string) => {
    set({ isLoading: true, error: null });
    try {
      const diploma = await diplomaApi.getDiploma(id);
      set({ currentDiploma: diploma, isLoading: false });
    } catch {
      set({ error: "Diplom topilmadi", isLoading: false });
    }
  },

  createDiploma: async (data: DiplomaCreateRequest) => {
    set({ isLoading: true, error: null });
    try {
      const diploma = await diplomaApi.createDiploma(data);
      set((state) => ({
        diplomas: [diploma, ...state.diplomas],
        isLoading: false,
      }));
      return diploma;
    } catch {
      set({ error: "Diplom yaratishda xatolik", isLoading: false });
      throw new Error("Diplom yaratishda xatolik");
    }
  },

  updateDiploma: async (id: string, data: DiplomaUpdateRequest) => {
    set({ isLoading: true, error: null });
    try {
      const diploma = await diplomaApi.updateDiploma(id, data);
      set((state) => ({
        diplomas: state.diplomas.map((d) => (d.id === id ? diploma : d)),
        currentDiploma: diploma,
        isLoading: false,
      }));
      return diploma;
    } catch {
      set({ error: "Diplomni yangilashda xatolik", isLoading: false });
      throw new Error("Diplomni yangilashda xatolik");
    }
  },

  revokeDiploma: async (id: string, reason: string) => {
    set({ isLoading: true, error: null });
    try {
      const diploma = await diplomaApi.revokeDiploma(id, reason);
      set((state) => ({
        diplomas: state.diplomas.map((d) => (d.id === id ? diploma : d)),
        currentDiploma: diploma,
        isLoading: false,
      }));
    } catch {
      set({ error: "Diplomni bekor qilishda xatolik", isLoading: false });
      throw new Error("Diplomni bekor qilishda xatolik");
    }
  },

  setFilter: (key, value) => {
    set((state) => ({ filters: { ...state.filters, [key]: value } }));
  },

  clearFilters: () => {
    set({ filters: { status: "", search: "", degree: "", year: "" } });
  },

  clearError: () => set({ error: null }),
}));
