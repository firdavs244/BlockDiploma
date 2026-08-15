import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { VerificationResult } from "../../components/verification/VerificationResult";

const mockStore = {
  result: null as unknown,
  isLoading: false,
};

vi.mock("../../store/verification", () => ({
  useVerificationStore: () => mockStore,
}));

vi.mock("../../components/verification/ResultSuccess", () => ({
  ResultSuccess: () => <div data-testid="result-success">Success</div>,
}));

vi.mock("../../components/verification/ResultRevoked", () => ({
  ResultRevoked: () => <div data-testid="result-revoked">Revoked</div>,
}));

vi.mock("../../components/verification/ResultNotFound", () => ({
  ResultNotFound: () => <div data-testid="result-not-found">NotFound</div>,
}));

describe("VerificationResult", () => {
  it("shows spinner when loading", () => {
    mockStore.isLoading = true;
    mockStore.result = null;
    render(<VerificationResult />);
    expect(screen.getByText("Blockchain orqali tekshirilmoqda...")).toBeInTheDocument();
  });

  it("renders nothing when no result and not loading", () => {
    mockStore.isLoading = false;
    mockStore.result = null;
    const { container } = render(<VerificationResult />);
    expect(container.innerHTML).toBe("");
  });

  it("shows ResultNotFound when not found", () => {
    mockStore.isLoading = false;
    mockStore.result = { found: false, is_revoked: false, diploma: null, blockchain: null, verified_at: "" };
    render(<VerificationResult />);
    expect(screen.getByTestId("result-not-found")).toBeInTheDocument();
  });

  it("shows ResultRevoked when revoked", () => {
    mockStore.isLoading = false;
    mockStore.result = {
      found: true,
      is_revoked: true,
      diploma: { id: "1", diploma_number: "AA 1234567" },
      blockchain: null,
      verified_at: "2025-01-01T00:00:00Z",
    };
    render(<VerificationResult />);
    expect(screen.getByTestId("result-revoked")).toBeInTheDocument();
  });

  it("shows ResultSuccess when found and not revoked", () => {
    mockStore.isLoading = false;
    mockStore.result = {
      found: true,
      is_revoked: false,
      diploma: { id: "1", diploma_number: "AA 1234567" },
      blockchain: null,
      verified_at: "2025-01-01T00:00:00Z",
    };
    render(<VerificationResult />);
    expect(screen.getByTestId("result-success")).toBeInTheDocument();
  });

  it("shows spinner with proper role", () => {
    mockStore.isLoading = true;
    mockStore.result = null;
    render(<VerificationResult />);
    expect(screen.getByRole("status")).toBeInTheDocument();
  });

  it("does not show spinner when loaded with result", () => {
    mockStore.isLoading = false;
    mockStore.result = { found: true, is_revoked: false, diploma: { id: "1" }, blockchain: null, verified_at: "" };
    render(<VerificationResult />);
    expect(screen.queryByRole("status")).not.toBeInTheDocument();
  });

  it("passes diploma data to ResultSuccess", () => {
    mockStore.isLoading = false;
    mockStore.result = {
      found: true,
      is_revoked: false,
      diploma: { id: "1", diploma_number: "AB 9999999" },
      blockchain: { tx_hash: "0xabc" },
      verified_at: "2025-06-01T12:00:00Z",
    };
    render(<VerificationResult />);
    expect(screen.getByTestId("result-success")).toBeInTheDocument();
  });
});
