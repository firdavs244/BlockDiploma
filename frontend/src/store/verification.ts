import { create } from "zustand";
import * as verificationApi from "../api/verification";
import type { VerificationResponse } from "../types";

interface SearchHistoryEntry {
  query: string;
  found: boolean;
  timestamp: string;
}

interface VerificationState {
  result: VerificationResponse | null;
  isLoading: boolean;
  error: string | null;
  searchHistory: SearchHistoryEntry[];

  verifyByNumber: (diplomaNumber: string, universityCode: string) => Promise<void>;
  verifyByHash: (hash: string) => Promise<void>;
  clearResult: () => void;
  clearError: () => void;
}

export const useVerificationStore = create<VerificationState>((set, get) => ({
  result: null,
  isLoading: false,
  error: null,
  searchHistory: [],

  verifyByNumber: async (diplomaNumber: string, universityCode: string) => {
    set({ isLoading: true, error: null, result: null });
    try {
      const result = await verificationApi.verifyByNumber({
        diploma_number: diplomaNumber,
        university_code: universityCode,
      });
      const history = [
        { query: `${diplomaNumber} / ${universityCode}`, found: result.found, timestamp: new Date().toISOString() },
        ...get().searchHistory,
      ].slice(0, 10);
      set({ result, isLoading: false, searchHistory: history });
    } catch {
      set({ error: "Tekshirishda xatolik yuz berdi. Qayta urinib ko'ring.", isLoading: false });
    }
  },

  verifyByHash: async (hash: string) => {
    set({ isLoading: true, error: null, result: null });
    try {
      const result = await verificationApi.verifyByHashGet(hash);
      const history = [
        { query: hash, found: result.found, timestamp: new Date().toISOString() },
        ...get().searchHistory,
      ].slice(0, 10);
      set({ result, isLoading: false, searchHistory: history });
    } catch {
      set({ error: "Tekshirishda xatolik yuz berdi. Qayta urinib ko'ring.", isLoading: false });
    }
  },

  clearResult: () => set({ result: null, error: null }),
  clearError: () => set({ error: null }),
}));
