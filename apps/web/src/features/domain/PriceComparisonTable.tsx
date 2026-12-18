import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import type { DomainPriceComparison } from "@/lib/api/types";
import { formatUsd, formatUtcTimestamp } from "@/lib/format";

interface PriceComparisonTableProps {
  comparison: DomainPriceComparison;
  appMode: "demo" | "live";
  isAvailable: boolean;
}

export function PriceComparisonTable({
  comparison,
  appMode,
  isAvailable,
}: PriceComparisonTableProps) {
  return (
    <section
      id="prices"
      aria-labelledby="price-comparison-heading"
      className="space-y-4 rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] p-5"
    >
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2
            id="price-comparison-heading"
            className="text-base font-semibold text-[var(--text-primary)]"
          >
            Registrar Price Comparison
          </h2>
          <p className="text-xs text-[var(--text-muted)]">
            Sorted purely by 3-year cost and registration price—never by
            affiliate commission.{" "}
            <Link
              href="/affiliate-disclosure"
              className="text-[var(--accent-primary)] underline underline-offset-2"
            >
              Affiliate disclosure
            </Link>
            .
          </p>
        </div>
        {appMode === "demo" ? <Badge variant="accent">Demo data</Badge> : null}
      </div>

      {comparison.quotes.length === 0 ? (
        <p className="text-sm text-[var(--text-muted)]">
          No registrar pricing records are currently available for{" "}
          <span className="font-mono">{comparison.target}</span>.
        </p>
      ) : (
        <div
          tabIndex={0}
          role="region"
          aria-labelledby="registrar-prices-caption"
          className="table-region"
        >
          <table className="responsive-table">
            <caption id="registrar-prices-caption" className="visually-hidden">
              Registrar prices for {comparison.target}
            </caption>
            <thead>
              <tr>
                <th scope="col">Registrar</th>
                <th scope="col">1st Year</th>
                <th scope="col">Renewal</th>
                <th scope="col">Transfer</th>
                <th scope="col">Est. 3-Year Cost</th>
                <th scope="col">Verified Features</th>
                <th scope="col">Updated</th>
                <th scope="col">Action</th>
              </tr>
            </thead>
            <tbody>
              {comparison.quotes.map((q) => {
                const isCheapestReg =
                  comparison.cheapest_reg_slug === q.registrar_slug;
                const isCheapestRenew =
                  comparison.cheapest_renew_slug === q.registrar_slug;
                const isBest3Yr =
                  comparison.best_three_year_slug === q.registrar_slug;

                return (
                  <tr key={q.registrar_slug}>
                    <th
                      scope="row"
                      className="font-medium text-[var(--text-primary)]"
                    >
                      <div className="space-y-1">
                        <div>{q.registrar_name}</div>
                        <div className="flex flex-wrap gap-1">
                          {isCheapestReg ? (
                            <Badge variant="available">Cheapest 1st yr</Badge>
                          ) : null}
                          {isCheapestRenew ? (
                            <Badge variant="accent">Cheapest renewal</Badge>
                          ) : null}
                          {isBest3Yr ? <Badge>Best 3-yr</Badge> : null}
                          {q.min_years > 1 ? (
                            <Badge>{q.min_years}-yr min</Badge>
                          ) : null}
                          {q.is_promo && q.promo_note ? (
                            <Badge>{q.promo_note}</Badge>
                          ) : null}
                        </div>
                      </div>
                    </th>
                    <td
                      data-label="1st Year"
                      className="font-mono text-xs font-semibold text-[var(--text-primary)]"
                    >
                      {formatUsd(q.registration_price)}
                    </td>
                    <td data-label="Renewal" className="font-mono text-xs">
                      {formatUsd(q.renewal_price)}
                    </td>
                    <td data-label="Transfer" className="font-mono text-xs">
                      {formatUsd(q.transfer_price)}
                    </td>
                    <td
                      data-label="Est. 3-Year Cost"
                      className="font-mono text-xs font-medium"
                    >
                      {formatUsd(q.three_year_cost)}
                    </td>
                    <td
                      data-label="Features"
                      className="text-xs text-[var(--text-muted)]"
                    >
                      {q.features.join(", ")}
                    </td>
                    <td
                      data-label="Updated"
                      className="text-xs text-[var(--text-muted)]"
                    >
                      {formatUtcTimestamp(q.updated_at)}
                    </td>
                    <td data-label="Action">
                      {!isAvailable ? (
                        <span className="text-xs text-[var(--text-muted)]">
                          Unavailable
                        </span>
                      ) : appMode === "demo" ? (
                        <button
                          type="button"
                          disabled
                          title="Demo mode: outbound affiliate links activate in Milestone 2"
                          className="inline-flex h-7 items-center rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] px-2.5 text-xs text-[var(--text-muted)] opacity-75"
                        >
                          Buy (Demo)
                        </button>
                      ) : (
                        <a
                          href={`/go/${encodeURIComponent(q.registrar_slug)}/${encodeURIComponent(comparison.target)}`}
                          rel="sponsored nofollow noopener"
                          className="inline-flex h-7 items-center rounded-[var(--radius-sm)] bg-[var(--accent-primary)] px-2.5 text-xs font-medium text-[var(--accent-primary-fg)] hover:bg-[var(--accent-primary-hover)]"
                        >
                          Register
                        </a>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      <p className="text-xs text-[var(--text-muted)]">
        Display currency: USD. Final checkout currency and taxes are determined
        by the registrar.{" "}
        <Link
          href="/how-pricing-works"
          className="text-[var(--accent-primary)] underline underline-offset-2"
        >
          How pricing comparison works
        </Link>
        .
      </p>
    </section>
  );
}
