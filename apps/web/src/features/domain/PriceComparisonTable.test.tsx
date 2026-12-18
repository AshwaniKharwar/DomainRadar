import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { PriceComparisonTable } from "./PriceComparisonTable";

describe("PriceComparisonTable", () => {
  it("highlights cheapest 1st year, renewal, and 3-year options neutrally", () => {
    render(
      <PriceComparisonTable
        appMode="demo"
        isAvailable={true}
        comparison={{
          target: "kestrel.tech",
          currency: "USD",
          cheapest_reg_slug: "promo-reg",
          cheapest_renew_slug: "steady-reg",
          best_three_year_slug: "steady-reg",
          quotes: [
            {
              registrar_slug: "steady-reg",
              registrar_name: "SteadyReg (Demo)",
              tld: ".tech",
              registration_price: 6.99,
              renewal_price: 30.0,
              transfer_price: 30.0,
              three_year_cost: 66.99,
              currency: "USD",
              min_years: 1,
              is_premium: false,
              is_promo: false,
              promo_note: null,
              features: ["WHOIS privacy"],
              source: "demo",
              updated_at: "2026-12-18T08:00:00Z",
              is_demo: true,
            },
            {
              registrar_slug: "promo-reg",
              registrar_name: "PromoReg (Demo)",
              tld: ".tech",
              registration_price: 3.99,
              renewal_price: 44.0,
              transfer_price: 40.0,
              three_year_cost: 91.99,
              currency: "USD",
              min_years: 1,
              is_premium: false,
              is_promo: true,
              promo_note: "Renews higher",
              features: ["DNSSEC"],
              source: "demo",
              updated_at: "2026-12-18T08:00:00Z",
              is_demo: true,
            },
          ],
        }}
      />,
    );

    expect(screen.getByText("Cheapest 1st yr")).toBeInTheDocument();
    expect(screen.getByText("Cheapest renewal")).toBeInTheDocument();
    expect(screen.getByText("Best 3-yr")).toBeInTheDocument();
    expect(screen.getByText("Demo data")).toBeInTheDocument();
  });
});
