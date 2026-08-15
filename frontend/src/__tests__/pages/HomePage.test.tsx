import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { MemoryRouter } from "react-router-dom";
import HomePage from "../../pages/HomePage";

vi.mock("../../components/home/HeroSection", () => ({
  HeroSection: () => <div data-testid="hero-section">Hero</div>,
}));

vi.mock("../../components/home/FeaturesSection", () => ({
  FeaturesSection: () => <div data-testid="features-section">Features</div>,
}));

vi.mock("../../components/home/HowItWorksSection", () => ({
  HowItWorksSection: () => <div data-testid="how-it-works-section">HowItWorks</div>,
}));

vi.mock("../../components/home/StatsSection", () => ({
  StatsSection: () => <div data-testid="stats-section">Stats</div>,
}));

vi.mock("../../components/home/CTASection", () => ({
  CTASection: () => <div data-testid="cta-section">CTA</div>,
}));

function renderPage() {
  return render(
    <MemoryRouter>
      <HomePage />
    </MemoryRouter>,
  );
}

describe("HomePage", () => {
  it("renders HeroSection", () => {
    renderPage();
    expect(screen.getByTestId("hero-section")).toBeInTheDocument();
  });

  it("renders FeaturesSection", () => {
    renderPage();
    expect(screen.getByTestId("features-section")).toBeInTheDocument();
  });

  it("renders HowItWorksSection", () => {
    renderPage();
    expect(screen.getByTestId("how-it-works-section")).toBeInTheDocument();
  });

  it("renders StatsSection", () => {
    renderPage();
    expect(screen.getByTestId("stats-section")).toBeInTheDocument();
  });

  it("renders CTASection", () => {
    renderPage();
    expect(screen.getByTestId("cta-section")).toBeInTheDocument();
  });
});
