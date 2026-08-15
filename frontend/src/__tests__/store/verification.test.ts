import { describe, it, expect, vi, beforeEach } from "vitest";
import { useVerificationStore } from "../../store/verification";

const resultData = {
  found: true,
  is_revoked: false,
  diploma: { id: "1", diploma_number: "AA 1234567" },
  blockchain: { tx_hash: "0xabc" },
  verified_at: "2025-01-01T00:00:00Z",
};

vi.mock("../../api/verification", () => ({
  verifyByNumber: vi.fn().mockResolvedValue({
    found: true,
    is_revoked: false,
    diploma: { id: "1", diploma_number: "AA 1234567" },
    blockchain: { tx_hash: "0xabc" },
    verified_at: "2025-01-01T00:00:00Z",
  }),
  verifyByHashGet: vi.fn().mockResolvedValue({
    found: true,
    is_revoked: false,
    diploma: { id: "1", diploma_number: "AA 1234567" },
    blockchain: { tx_hash: "0xabc" },
    verified_at: "2025-01-01T00:00:00Z",
  }),
  verifyByHash: vi.fn().mockResolvedValue({
    found: true,
    is_revoked: false,
    diploma: { id: "1", diploma_number: "AA 1234567" },
    blockchain: { tx_hash: "0xabc" },
    verified_at: "2025-01-01T00:00:00Z",
  }),
}));

describe("useVerificationStore", () => {
  beforeEach(() => {
    useVerificationStore.setState({
      result: null,
      isLoading: false,
      error: null,
      searchHistory: [],
    });
  });

  it("has correct initial state", () => {
    const state = useVerificationStore.getState();
    expect(state.result).toBeNull();
    expect(state.isLoading).toBe(false);
    expect(state.error).toBeNull();
    expect(state.searchHistory).toEqual([]);
  });

  it("verifyByNumber sets result on success", async () => {
    await useVerificationStore.getState().verifyByNumber("AA 1234567", "BUXDU");
    const state = useVerificationStore.getState();
    expect(state.result).toBeTruthy();
    expect(state.result?.found).toBe(true);
    expect(state.isLoading).toBe(false);
  });

  it("verifyByNumber adds to search history", async () => {
    await useVerificationStore.getState().verifyByNumber("AA 1234567", "BUXDU");
    const state = useVerificationStore.getState();
    expect(state.searchHistory).toHaveLength(1);
    expect(state.searchHistory[0].query).toContain("AA 1234567");
  });

  it("clearResult resets state", () => {
    useVerificationStore.setState({ result: resultData as never, error: "err" });
    useVerificationStore.getState().clearResult();
    expect(useVerificationStore.getState().result).toBeNull();
    expect(useVerificationStore.getState().error).toBeNull();
  });

  it("clearError only clears error", () => {
    useVerificationStore.setState({ error: "some error", result: resultData as never });
    useVerificationStore.getState().clearError();
    expect(useVerificationStore.getState().error).toBeNull();
    expect(useVerificationStore.getState().result).toBeTruthy();
  });
});
