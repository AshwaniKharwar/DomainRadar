"use client";

import Link from "next/link";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useState } from "react";
import { AvailabilityBadge } from "@/components/ui/availability-badge";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { CopyButton } from "@/components/ui/copy-button";
import { EmptyState } from "@/components/ui/empty-state";
import { SaveButton } from "@/components/ui/save-button";
import { ScoreBadge } from "@/components/ui/score-badge";
import type { FeedPage } from "@/lib/api/types";
import { formatUsd, formatUtcTimestamp } from "@/lib/format";

interface DomainFeedTableProps {
  page: FeedPage;
  appMode: "demo" | "live";
}

export function DomainFeedTable({ page, appMode }: DomainFeedTableProps) {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const [cursorHistory, setCursorHistory] = useState<string[]>([]);

  const currentCursor = searchParams.get("cursor");

  function goToCursor(nextCursor: string | null) {
    const params = new URLSearchParams(searchParams.toString());
    if (nextCursor) {
      params.set("cursor", nextCursor);
    } else {
      params.delete("cursor");
    }
    const qs = params.toString();
    router.push(qs ? `${pathname}?${qs}` : pathname);
  }

  function handleNext() {
    if (!page.next_cursor) {
      return;
    }
    setCursorHistory((prev) => [...prev, currentCursor ?? ""]);
    goToCursor(page.next_cursor);
  }

  function handlePrev() {
    if (cursorHistory.length === 0) {
      goToCursor(null);
      return;
    }
    const prevCursor = cursorHistory[cursorHistory.length - 1] || null;
    setCursorHistory((prev) => prev.slice(0, -1));
    goToCursor(prevCursor);
  }

  if (page.items.length === 0) {
    return (
      <EmptyState
        title="No domains match these filters"
        description="Try widening your price ceiling, extension, or character length filters."
        action={
          <Link
            href={pathname}
            className="inline-flex h-9 items-center rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-4 text-sm font-medium text-[var(--text-primary)] hover:bg-[var(--bg-hover)]"
          >
            Clear all filters
          </Link>
        }
      />
    );
  }

  return (
    <div className="space-y-4">
      <div
        tabIndex={0}
        role="region"
        aria-labelledby="discovery-table-caption"
        className="table-region"
      >
        <table className="responsive-table">
          <caption id="discovery-table-caption" className="visually-hidden">
            Domain discovery catalog with AI scores and registrar pricing
          </caption>
          <thead>
            <tr>
              <th scope="col">Domain</th>
              <th scope="col">Industry</th>
              <th scope="col">AI Score</th>
              <th scope="col">Length</th>
              <th scope="col">Registration</th>
              <th scope="col">Renewal</th>
              <th scope="col">Cheapest Registrar</th>
              <th scope="col">Save</th>
              <th scope="col">Buy</th>
            </tr>
          </thead>
          <tbody>
            {page.items.map((item) => (
              <tr key={item.id}>
                <th scope="row" className="font-normal">
                  <div className="flex flex-wrap items-center gap-2">
                    <Link
                      href={`/domain/${encodeURIComponent(item.name)}`}
                      className="font-mono text-sm font-medium text-[var(--text-primary)] hover:text-[var(--accent-primary)] hover:underline"
                    >
                      {item.name}
                    </Link>
                    <AvailabilityBadge status={item.availability_status} />
                    {item.is_premium ? <Badge>Premium</Badge> : null}
                    <CopyButton value={item.name} />
                  </div>
                  <div className="mt-0.5 text-[11px] text-[var(--text-muted)]">
                    Verified: {formatUtcTimestamp(item.availability_checked_at)}
                    {item.is_demo ? " · Demo" : ""}
                  </div>
                </th>
                <td data-label="Industry">
                  <div className="flex flex-wrap gap-1">
                    {item.industries.slice(0, 2).map((ind, idx) => {
                      const slug = item.industry_slugs[idx];
                      return slug ? (
                        <Link
                          key={slug}
                          href={`/industries/${slug}`}
                          className="inline-flex rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] px-2 py-0.5 text-xs text-[var(--text-muted)] hover:text-[var(--text-primary)]"
                        >
                          {ind}
                        </Link>
                      ) : (
                        <Badge key={ind}>{ind}</Badge>
                      );
                    })}
                  </div>
                </td>
                <td data-label="AI Score">
                  <ScoreBadge score={item.score_total} />
                </td>
                <td data-label="Length" className="font-mono text-xs">
                  {item.length} chars
                </td>
                <td
                  data-label="Registration"
                  className="font-mono text-xs font-medium text-[var(--text-primary)]"
                >
                  {formatUsd(item.best_reg_price_usd)}
                </td>
                <td
                  data-label="Renewal"
                  className="font-mono text-xs text-[var(--text-muted)]"
                >
                  {formatUsd(item.best_renew_price_usd)}
                </td>
                <td data-label="Cheapest Registrar">
                  <div className="flex flex-col">
                    <span className="text-xs font-medium text-[var(--text-primary)]">
                      {item.cheapest_registrar_name ?? "—"}
                    </span>
                    <Link
                      href={`/domain/${encodeURIComponent(item.name)}#prices`}
                      className="text-[11px] text-[var(--accent-primary)] hover:underline"
                    >
                      All prices
                    </Link>
                  </div>
                </td>
                <td data-label="Save">
                  <SaveButton
                    entry={{
                      name: item.name,
                      tld: item.tld,
                      score_total: item.score_total,
                      best_reg_price_usd: item.best_reg_price_usd,
                      best_renew_price_usd: item.best_renew_price_usd,
                      best_three_year_cost_usd: item.best_three_year_cost_usd,
                      cheapest_registrar_name: item.cheapest_registrar_name,
                      industries: item.industries,
                      availability_status: item.availability_status,
                    }}
                  />
                </td>
                <td data-label="Buy">
                  {appMode === "demo" ? (
                    <Link
                      href={`/domain/${encodeURIComponent(item.name)}#prices`}
                      className="inline-flex h-7 items-center rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] px-2.5 text-xs font-medium text-[var(--text-primary)] hover:bg-[var(--bg-hover)]"
                      title="Demo mode: view registrar price comparison"
                    >
                      Compare
                    </Link>
                  ) : (
                    <Link
                      href={`/domain/${encodeURIComponent(item.name)}#prices`}
                      className="inline-flex h-7 items-center rounded-[var(--radius-sm)] bg-[var(--accent-primary)] px-2.5 text-xs font-medium text-[var(--accent-primary-fg)] hover:bg-[var(--accent-primary-hover)]"
                    >
                      Buy
                    </Link>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="flex items-center justify-between gap-4">
        <p className="text-xs text-[var(--text-muted)]">
          Showing {page.items.length} domains (page size {page.limit}).
        </p>
        <div className="flex items-center gap-2">
          <Button
            type="button"
            variant="secondary"
            size="sm"
            disabled={!currentCursor && cursorHistory.length === 0}
            onClick={handlePrev}
          >
            Previous
          </Button>
          <Button
            type="button"
            variant="secondary"
            size="sm"
            disabled={!page.has_more || !page.next_cursor}
            onClick={handleNext}
          >
            Next
          </Button>
        </div>
      </div>
    </div>
  );
}
