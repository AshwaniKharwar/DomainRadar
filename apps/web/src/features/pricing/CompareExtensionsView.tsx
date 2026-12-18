import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { EmptyState } from "@/components/ui/empty-state";
import type { PriceComparison, RegistrarSummary } from "@/lib/api/types";
import { formatUsd, formatUtcTimestamp } from "@/lib/format";

interface CompareExtensionsViewProps {
  comparisons: PriceComparison[];
  registrars: RegistrarSummary[];
  selectedTld?: string;
  appMode: "demo" | "live";
}

export function CompareExtensionsView({
  comparisons,
  registrars,
  selectedTld,
  appMode,
}: CompareExtensionsViewProps) {
  const activeComparison = selectedTld
    ? (comparisons.find((c) => c.target === selectedTld) ?? comparisons[0])
    : comparisons[0];

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
            Registrar Price Comparison
          </h1>
          <p className="mt-1 text-sm text-[var(--text-muted)]">
            Standard TLD registration, renewal, transfer, and estimated 3-year
            cost across registrars. Highlights never depend on affiliate
            commissions.{" "}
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

      {comparisons.length === 0 ? (
        <EmptyState
          title="No registrar pricing data available"
          description="Seed demo pricing in demo mode or configure verified registrar adapters in live mode."
        />
      ) : (
        <>
          <div
            role="navigation"
            aria-label="Filter by extension"
            className="flex flex-wrap gap-1.5"
          >
            {comparisons.map((comp) => {
              const active = comp.target === activeComparison?.target;
              return (
                <Link
                  key={comp.target}
                  href={`/compare?tld=${encodeURIComponent(comp.target)}`}
                  aria-current={active ? "page" : undefined}
                  className={`inline-flex h-8 items-center rounded-[var(--radius-sm)] border px-3 font-mono text-xs transition-colors ${
                    active
                      ? "border-[var(--accent-primary)] bg-[var(--accent-primary)]/5 font-semibold text-[var(--accent-primary)]"
                      : "border-[var(--border-subtle)] bg-[var(--bg-primary)] text-[var(--text-muted)] hover:bg-[var(--bg-secondary)] hover:text-[var(--text-primary)]"
                  }`}
                >
                  {comp.target}
                </Link>
              );
            })}
          </div>

          {activeComparison ? (
            <section className="space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="font-mono text-lg font-semibold text-[var(--text-primary)]">
                  {activeComparison.target} Standard Pricing (
                  {activeComparison.currency})
                </h2>
                {activeComparison.quotes[0]?.min_years &&
                activeComparison.quotes[0].min_years > 1 ? (
                  <Badge>
                    Minimum registration: {activeComparison.quotes[0].min_years}{" "}
                    years
                  </Badge>
                ) : null}
              </div>

              <div
                tabIndex={0}
                role="region"
                aria-labelledby="compare-tld-caption"
                className="table-region"
              >
                <table className="responsive-table">
                  <caption id="compare-tld-caption" className="visually-hidden">
                    Standard {activeComparison.target} pricing across registrars
                  </caption>
                  <thead>
                    <tr>
                      <th scope="col">Registrar</th>
                      <th scope="col">1st Year</th>
                      <th scope="col">Renewal</th>
                      <th scope="col">Transfer</th>
                      <th scope="col">Est. 3-Year Cost</th>
                      <th scope="col">Features</th>
                      <th scope="col">Updated</th>
                    </tr>
                  </thead>
                  <tbody>
                    {activeComparison.quotes.map((q) => (
                      <tr key={q.registrar_slug}>
                        <th
                          scope="row"
                          className="font-medium text-[var(--text-primary)]"
                        >
                          <div className="space-y-1">
                            <div>{q.registrar_name}</div>
                            <div className="flex flex-wrap gap-1">
                              {activeComparison.cheapest_reg_slug ===
                              q.registrar_slug ? (
                                <Badge variant="available">
                                  Cheapest 1st yr
                                </Badge>
                              ) : null}
                              {activeComparison.cheapest_renew_slug ===
                              q.registrar_slug ? (
                                <Badge variant="accent">Cheapest renewal</Badge>
                              ) : null}
                              {activeComparison.best_three_year_slug ===
                              q.registrar_slug ? (
                                <Badge>Best 3-yr</Badge>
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
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          ) : null}

          {registrars.length > 0 ? (
            <section className="space-y-3 border-t border-[var(--border-subtle)] pt-6">
              <h2 className="text-base font-semibold text-[var(--text-primary)]">
                Compared Registrars
              </h2>
              <div className="grid gap-3 sm:grid-cols-2">
                {registrars.map((reg) => (
                  <div
                    key={reg.slug}
                    className="space-y-1.5 rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] p-4"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-sm font-medium text-[var(--text-primary)]">
                        {reg.name}
                      </span>
                      <Badge>{reg.pricing_source_label}</Badge>
                    </div>
                    <p className="text-xs text-[var(--text-muted)]">
                      Features: {reg.verified_features.join(" · ")}
                    </p>
                  </div>
                ))}
              </div>
            </section>
          ) : null}
        </>
      )}
    </div>
  );
}
