import { describe, it, expect, vi, beforeEach } from "vitest";
import { useAuthStore } from "../../store/auth";

vi.mock("../../api/auth", () => ({
  login: vi.fn().mockResolvedValue({
    access_token: "test-access",
    refresh_token: "test-refresh",
    token_type: "bearer",
  }),
  getProfile: vi.fn().mockResolvedValue({
    id: "1",
    email: "test@test.uz",
    full_name: "Test User",
    role: "UNIVERSITY_ADMIN",
    university_id: "u1",
    university_name: "Test Uni",
    is_active: true,
  }),
  refreshToken: vi.fn().mockResolvedValue({
    access_token: "new-access",
    refresh_token: "new-refresh",
    token_type: "bearer",
  }),
}));

describe("useAuthStore", () => {
  beforeEach(() => {
    useAuthStore.setState({
      user: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,
    });
    localStorage.clear();
  });

  it("has correct initial state", () => {
    const state = useAuthStore.getState();
    expect(state.user).toBeNull();
    expect(state.isAuthenticated).toBe(false);
    expect(state.isLoading).toBe(false);
    expect(state.error).toBeNull();
  });

  it("clears error", () => {
    useAuthStore.setState({ error: "some error" });
    useAuthStore.getState().clearError();
    expect(useAuthStore.getState().error).toBeNull();
  });

  it("logout clears state and localStorage", () => {
    localStorage.setItem("blockdiploma_access_token", "token");
    localStorage.setItem("blockdiploma_refresh_token", "refresh");
    useAuthStore.setState({ user: { id: "1" } as never, isAuthenticated: true });
    useAuthStore.getState().logout();
    expect(useAuthStore.getState().user).toBeNull();
    expect(useAuthStore.getState().isAuthenticated).toBe(false);
    expect(localStorage.getItem("blockdiploma_access_token")).toBeNull();
  });

  it("login sets tokens and authenticates", async () => {
    await useAuthStore.getState().login("test@test.uz", "password");
    expect(useAuthStore.getState().isAuthenticated).toBe(true);
    expect(localStorage.getItem("blockdiploma_access_token")).toBe("test-access");
    expect(localStorage.getItem("blockdiploma_refresh_token")).toBe("test-refresh");
  });

  it("login sets user profile", async () => {
    await useAuthStore.getState().login("test@test.uz", "password");
    expect(useAuthStore.getState().user?.full_name).toBe("Test User");
  });

  it("initialize does nothing without token", async () => {
    await useAuthStore.getState().initialize();
    expect(useAuthStore.getState().isAuthenticated).toBe(false);
  });
});
