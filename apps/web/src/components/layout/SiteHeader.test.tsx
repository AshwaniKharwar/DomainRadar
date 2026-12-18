import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { SiteHeader } from "./SiteHeader";

describe("SiteHeader", () => {
  it("renders brand name, core navigation links, and demo banner in demo mode", () => {
    render(
      <SiteHeader
        appName="DomainRadar"
        appMode="demo"
        hasTrending={false}
        hasAuctions={false}
      />,
    );

    expect(screen.getByText("DomainRadar")).toBeInTheDocument();
    expect(screen.getByText("Demo data")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Discover" })).toBeInTheDocument();
    expect(
      screen.getByRole("link", { name: "Industries" }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("link", { name: "Price Comparison" }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("link", { name: "AI Generator" }),
    ).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Trending" })).toBeNull();
    expect(screen.queryByRole("link", { name: "Auctions" })).toBeNull();
  });

  it("hides demo banner in live mode and reveals gated links when data exists", () => {
    render(
      <SiteHeader
        appName="CustomBrand"
        appMode="live"
        hasTrending={true}
        hasAuctions={true}
      />,
    );

    expect(screen.getByText("CustomBrand")).toBeInTheDocument();
    expect(screen.queryByText("Demo data")).toBeNull();
    expect(screen.getByRole("link", { name: "Trending" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Auctions" })).toBeInTheDocument();
  });
});
