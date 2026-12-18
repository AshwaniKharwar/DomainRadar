"use client";

import { Download, Trash2 } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { AvailabilityBadge } from "@/components/ui/availability-badge";
import { Button } from "@/components/ui/button";
import { CopyButton } from "@/components/ui/copy-button";
import { EmptyState } from "@/components/ui/empty-state";
import { ScoreBadge } from "@/components/ui/score-badge";
import { formatUsd } from "@/lib/format";
import { buildSavedCsv, useSavedDomains } from "@/lib/saved/storage";

export function SavedDomainsView() {
  const { items, remove } = useSavedDomains();
  const [selectedNames, setSelectedNames] = useState<string[]>([]);

  function toggleCompare(name: string) {
    setSelectedNames((prev) => {
      if (prev.includes(name)) {
        return prev.filter((n) => n !== name);
      }
      if (prev.length >= 4) {
        return prev;
      }
      return [...prev, name];
    });
  }

  function handleExportCsv() {
    const csv = buildSavedCsv(items);
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "domainradar-saved.csv";
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  }

  const comparedItems = items.filter((item) =>
    selectedNames.includes(item.name),
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
            Saved Domains
          </h1>
          <p className="mt-1 text-sm text-[var(--text-muted)]">
            Shortlist stored locally in your browser. Select up to 4 domains to
            compare side-by-side. Account sync and email watchlists arrive in
            Milestone 4.
          </p>
        </div>

        {items.length > 0 ? (
          <Button variant="secondary" size="sm" onClick={handleExportCsv}>
            <Download className="h-3.5 w-3.5" aria-hidden="true" />
            <span>Export CSV</span>
          </Button>
        ) : null}
      </div>

      {items.length === 0 ? (
        <EmptyState
          title="No saved domains yet"
          description="Save domains from the Discovery feed or Domain detail pages to build a shortlist and compare prices."
          action={
            <Link
              href="/discover"
              className="inline-flex h-9 items-center rounded-[var(--radius-sm)] bg-[var(--accent-primary)] px-4 text-sm font-medium text-[var(--accent-primary-fg)] hover:bg-[var(--accent-primary-hover)]"
            >
              Browse Discover feed
            </Link>
          }
        />
      ) : (
        <>
          <div
            tabIndex={0}
            role="region"
            aria-labelledby="saved-table-caption"
            className="table-region"
          >
            <table className="responsive-table">
              <caption id="saved-table-caption" className="visually-hidden">
                Saved domains shortlist
              </caption>
              <thead>
                <tr>
                  <th scope="col">Compare</th>
                  <th scope="col">Domain</th>
                  <th scope="col">Status</th>
                  <th scope="col">AI Score</th>
                  <th scope="col">1st Year</th>
                  <th scope="col">Renewal</th>
                  <th scope="col">Cheapest Registrar</th>
                  <th scope="col">Actions</th>
                </tr>
              </thead>
              <tbody>
                {items.map((item) => {
                  const isSelected = selectedNames.includes(item.name);
                  return (
                    <tr key={item.name}>
                      <td data-label="Compare">
                        <input
                          type="checkbox"
                          checked={isSelected}
                          aria-label={`Select ${item.name} for comparison`}
                          disabled={!isSelected && selectedNames.length >= 4}
                          onChange={() => toggleCompare(item.name)}
                          className="h-4 w-4 accent-[var(--accent-primary)]"
                        />
                      </td>
                      <th scope="row" className="font-normal">
                        <Link
                          href={`/domain/${encodeURIComponent(item.name)}`}
                          className="font-mono text-sm font-medium text-[var(--text-primary)] hover:text-[var(--accent-primary)] hover:underline"
                        >
                          {item.name}
                        </Link>
                      </th>
                      <td data-label="Status">
                        <AvailabilityBadge status={item.availability_status} />
                      </td>
                      <td data-label="AI Score">
                        <ScoreBadge score={item.score_total} />
                      </td>
                      <td data-label="1st Year" className="font-mono text-xs">
                        {formatUsd(item.best_reg_price_usd)}
                      </td>
                      <td data-label="Renewal" className="font-mono text-xs">
                        {formatUsd(item.best_renew_price_usd)}
                      </td>
                      <td data-label="Cheapest Registrar" className="text-xs">
                        {item.cheapest_registrar_name ?? "—"}
                      </td>
                      <td data-label="Actions">
                        <div className="flex items-center gap-1.5">
                          <CopyButton value={item.name} />
                          <button
                            type="button"
                            onClick={() => remove(item.name)}
                            aria-label={`Remove ${item.name}`}
                            className="inline-flex h-7 w-7 items-center justify-center rounded-[var(--radius-sm)] border border-[var(--border-subtle)] text-[var(--text-muted)] hover:bg-[var(--bg-secondary)] hover:text-[var(--text-primary)]"
                          >
                            <Trash2
                              className="h-3.5 w-3.5"
                              aria-hidden="true"
                            />
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          {comparedItems.length >= 2 ? (
            <section
              aria-labelledby="side-by-side-heading"
              className="space-y-3 rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] p-5"
            >
              <h2
                id="side-by-side-heading"
                className="text-base font-semibold text-[var(--text-primary)]"
              >
                Side-by-Side Comparison ({comparedItems.length})
              </h2>
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                {comparedItems.map((c) => (
                  <div
                    key={c.name}
                    className="space-y-2 rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] p-4 text-xs"
                  >
                    <Link
                      href={`/domain/${encodeURIComponent(c.name)}`}
                      className="block font-mono text-sm font-semibold text-[var(--text-primary)] hover:underline"
                    >
                      {c.name}
                    </Link>
                    <div className="flex justify-between">
                      <span className="text-[var(--text-muted)]">Score</span>
                      <span className="font-mono font-medium">
                        {c.score_total ?? "—"}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-[var(--text-muted)]">1st Yr</span>
                      <span className="font-mono">
                        {formatUsd(c.best_reg_price_usd)}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-[var(--text-muted)]">Renewal</span>
                      <span className="font-mono">
                        {formatUsd(c.best_renew_price_usd)}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-[var(--text-muted)]">
                        3-Yr Est.
                      </span>
                      <span className="font-mono">
                        {formatUsd(c.best_three_year_cost_usd)}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-[var(--text-muted)]">
                        Registrar
                      </span>
                      <span>{c.cheapest_registrar_name ?? "—"}</span>
                    </div>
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
