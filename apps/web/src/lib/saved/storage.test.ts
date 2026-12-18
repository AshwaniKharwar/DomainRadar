import { beforeEach, describe, expect, it } from "vitest";
import {
  buildSavedCsv,
  readSavedDomains,
  removeSavedDomain,
  toggleSavedDomain,
} from "./storage";

describe("saved domains localStorage store", () => {
  beforeEach(() => {
    window.localStorage.clear();
  });

  it("toggles and removes entries cleanly", () => {
    const entry = {
      name: "kestrel.ai",
      tld: ".ai",
      score_total: 88,
      best_reg_price_usd: 68,
      best_renew_price_usd: 68,
      best_three_year_cost_usd: 204,
      cheapest_registrar_name: "Porkbun (Demo)",
      industries: ["Artificial Intelligence"],
      availability_status: "available",
      saved_at: "2026-12-18T00:00:00.000Z",
    };

    expect(toggleSavedDomain(entry)).toBe(true);
    expect(readSavedDomains()).toHaveLength(1);
    expect(readSavedDomains()[0]?.name).toBe("kestrel.ai");

    removeSavedDomain("kestrel.ai");
    expect(readSavedDomains()).toHaveLength(0);
  });

  it("escapes CSV values cleanly", () => {
    const csv = buildSavedCsv([
      {
        name: "kestrel.ai",
        tld: ".ai",
        score_total: 88,
        best_reg_price_usd: 68,
        best_renew_price_usd: 68,
        best_three_year_cost_usd: 204,
        cheapest_registrar_name: "Porkbun (Demo)",
        industries: ["Artificial Intelligence", "AI Agents"],
        availability_status: "available",
        saved_at: "2026-12-18T00:00:00.000Z",
      },
    ]);
    expect(csv).toContain("domain,extension,status,ai_score");
    expect(csv).toContain('"kestrel.ai",".ai","available","88","68.00"');
  });
});
