import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

test.describe("M1 Discovery E2E & Accessibility", () => {
  test("browse -> filter via URL -> open detail -> save -> copy -> compare + axe checks", async ({
    page,
    context,
  }) => {
    await context.grantPermissions(["clipboard-read", "clipboard-write"]);
    // 1. Homepage renders hero, demo label, real computed stats, and search works
    await page.goto("/");
    await expect(
      page.getByRole("heading", { name: "Find a domain worth building on." }),
    ).toBeVisible();
    await expect(page.getByText("Demo data").first()).toBeVisible();
    await expect(page.getByLabel("Catalog statistics")).toBeVisible();

    const heroSearch = page.getByLabel(
      "Search a domain, keyword, or startup idea",
    );
    await heroSearch.fill("kestrel");
    await page.getByRole("button", { name: "Search" }).click();
    await expect(page.getByLabel("Search results")).toBeVisible();

    // 2. Browse Discover feed & filter via URL parameters
    await page.goto("/discover?tab=top_rated&tld=.ai&sort=reg_price_asc");
    await expect(
      page.getByRole("heading", { name: "Discover Domains" }),
    ).toBeVisible();
    await expect(page.getByText("Demo data").first()).toBeVisible();

    const firstRowDomainLink = page
      .locator("table.responsive-table tbody th a")
      .first();
    const firstDomainName = (await firstRowDomainLink.textContent())?.trim();
    expect(firstDomainName).toBeTruthy();
    expect(firstDomainName).toMatch(/\.ai$/);

    // Save a second domain from the table so we can compare two on /saved
    const secondSaveBtn = page
      .locator("table.responsive-table tbody tr")
      .nth(1)
      .getByRole("button", { name: /^Save / });
    await secondSaveBtn.click();

    // 3. Open domain detail page
    await firstRowDomainLink.click();
    await expect(
      page.getByRole("heading", { name: firstDomainName! }),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", { name: "Domain Score Breakdown" }),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", { name: "Registrar Price Comparison" }),
    ).toBeVisible();
    await expect(
      page.getByText(/not a financial valuation or resale guarantee/i),
    ).toBeVisible();

    // 4. Save & Copy on detail page
    await page.getByRole("button", { name: "Copy domain" }).click();
    await expect(page.getByRole("button", { name: /Copied/i })).toBeVisible();

    await page
      .getByRole("button", { name: `Save ${firstDomainName!}` })
      .click();
    await expect(
      page.getByRole("button", {
        name: `Remove ${firstDomainName!} from saved`,
      }),
    ).toBeVisible();

    // 5. Saved shortlist & side-by-side compare
    await page.goto("/saved");
    await expect(
      page.getByRole("heading", { name: "Saved Domains" }),
    ).toBeVisible();
    await expect(
      page.getByRole("link", { name: firstDomainName! }),
    ).toBeVisible();

    const checkboxes = page.locator(
      'table.responsive-table tbody input[type="checkbox"]',
    );
    await checkboxes.nth(0).check();
    await checkboxes.nth(1).check();
    await expect(page.getByText(/Side-by-Side Comparison/)).toBeVisible();

    // 6. Compare extensions page & Industries page
    await page.goto("/compare?tld=.ai");
    await expect(
      page.getByRole("heading", { name: "Registrar Price Comparison" }),
    ).toBeVisible();
    await expect(page.getByText("Cheapest 1st yr")).toBeVisible();

    await page.goto("/industries");
    await expect(
      page.getByRole("heading", { name: "Industries" }),
    ).toBeVisible();
    await expect(page.getByText("Artificial Intelligence")).toBeVisible();

    // 7. Axe accessibility audit on key M1 pages (no serious or critical violations)
    for (const route of [
      "/",
      "/discover?tab=top_rated",
      "/industries",
      `/domain/${encodeURIComponent(firstDomainName!)}`,
      "/compare",
      "/saved",
    ]) {
      await page.goto(route);
      await expect(page.locator("main h1")).toBeVisible();
      const results = await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa"])
        .analyze();
      const seriousOrCritical = results.violations.filter(
        (v) => v.impact === "serious" || v.impact === "critical",
      );
      expect(
        seriousOrCritical,
        `Accessibility violations on ${route}: ${JSON.stringify(seriousOrCritical)}`,
      ).toEqual([]);
    }
  });
});
