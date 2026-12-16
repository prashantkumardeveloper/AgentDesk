import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { SiteFooter } from "@/components/SiteFooter";
import { ThemeProvider } from "@/components/ThemeProvider";
import { SITE_CONFIG } from "@/config/site";
import LandingPage from "@/app/page";

// Mock matchMedia for jsdom
Object.defineProperty(window, "matchMedia", {
  writable: true,
  value: (query: string) => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: () => {},
    removeListener: () => {},
    addEventListener: () => {},
    removeEventListener: () => {},
    dispatchEvent: () => false,
  }),
});

describe("AgentDesk Frontend", () => {
  it("exposes centralized developer branding in SITE_CONFIG", () => {
    expect(SITE_CONFIG.name).toBe("AgentDesk");
    expect(SITE_CONFIG.developer.name).toBe("Prashant Kumar");
    expect(SITE_CONFIG.developer.email).toBe("developer.prashant.kumar@gmail.com");
    expect(SITE_CONFIG.developer.emailHref).toBe("mailto:developer.prashant.kumar@gmail.com");
    expect(SITE_CONFIG.developer.phone).toBe("+91 8102985206");
    expect(SITE_CONFIG.developer.phoneHref).toBe("tel:+918102985206");
  });

  it("renders SiteFooter with developer branding and mailto/tel links", () => {
    render(<SiteFooter />);
    expect(screen.getByText(/Designed & Developed by Prashant Kumar/i)).toBeInTheDocument();
    expect(screen.getByText(/Building intelligent AI-powered solutions\./i)).toBeInTheDocument();

    const emailLink = screen.getByRole("link", { name: /developer\.prashant\.kumar@gmail\.com/i });
    expect(emailLink).toHaveAttribute("href", "mailto:developer.prashant.kumar@gmail.com");

    const phoneLink = screen.getByRole("link", { name: /\+91 8102985206/i });
    expect(phoneLink).toHaveAttribute("href", "tel:+918102985206");
  });

  it("renders LandingPage with all 5 specialized agents and Contact & Support section", () => {
    render(
      <ThemeProvider>
        <LandingPage />
      </ThemeProvider>
    );
    expect(screen.getByRole("heading", { level: 1 })).toBeInTheDocument();
    expect(screen.getAllByText(/Router Agent/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/Billing Agent/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/Technical Support Agent/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/FAQ Agent/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/Human Escalation System/i).length).toBeGreaterThan(0);
    expect(screen.getByText(/About the Developer/i)).toBeInTheDocument();
  });
});
