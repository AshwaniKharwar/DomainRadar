import Link from "next/link";
import { AvailabilityBadge } from "@/components/ui/availability-badge";
import { Badge } from "@/components/ui/badge";
import { CopyButton } from "@/components/ui/copy-button";
import { SaveButton } from "@/components/ui/save-button";
import { ScoreBadge } from "@/components/ui/score-badge";
import type { SearchCandidate, SearchResult } from "@/lib/api/types";
import { formatUsd, formatUtcTimestamp } from "@/lib/format";

interface SearchResultsPanelProps {
  result: SearchResult;
}

const CLASSIFICATION_LABEL: Record<SearchResult["classification"], string> = {
  full_domain: "Exact domain lookup",
  keyword: "Keyword variations",
  idea: "Startup idea & catalog match",
};

function CandidateRow({ item }: { item: SearchCandidate }) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-3 rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-3.5 py-2.5">
      <div className="flex flex-wrap items-center gap-2.5">
        {item.in_catalog ? (
          <Link
            href={`/domain/${encodeURIComponent(item.name)}`}
            className="font-mono text-sm font-medium text-[var(--text-primary)] hover:text-[var(--accent-primary)] hover:underline"
          >
            {item.name}
          </Link>
        ) : (
          <span className="font-mono text-sm font-medium text-[var(--text-primary)]">
            {item.name}
          </span>
        )}
        <AvailabilityBadge status={item.status} />
        {item.is_demo ? <Badge variant="accent">Demo</Badge> : null}
        <span className="text-xs text-[var(--text-muted)]">
          Checked: {formatUtcTimestamp(item.checked_at)} ({item.source})
        </span>
      </div>

      <div className="flex items-center gap-2">
        <ScoreBadge score={item.score_total} />
        <span className="font-mono text-xs text-[var(--text-primary)]">
          {formatUsd(item.best_reg_price_usd)}
        </span>
        <CopyButton value={item.name} />
        <SaveButton
          entry={{
            name: item.name,
            tld: item.tld,
            score_total: item.score_total,
            best_reg_price_usd: item.best_reg_price_usd,
            best_renew_price_usd: null,
            best_three_year_cost_usd: null,
            cheapest_registrar_name: item.cheapest_registrar_name,
            industries: [],
            availability_status: item.status,
          }}
        />
        {item.in_catalog ? (
          <Link
            href={`/domain/${encodeURIComponent(item.name)}`}
            className="inline-flex h-7 items-center rounded-[var(--radius-sm)] border border-[var(--border-subtle)] px-2 text-xs font-medium text-[var(--text-primary)] hover:bg-[var(--bg-secondary)]"
          >
            Details
          </Link>
        ) : null}
      </div>
    </div>
  );
}

export function SearchResultsPanel({ result }: SearchResultsPanelProps) {
  return (
    <section
      aria-label="Search results"
      className="space-y-6 rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] p-5"
    >
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--border-subtle)] pb-3">
        <div>
          <h2 className="text-base font-semibold text-[var(--text-primary)]">
            Results for &ldquo;{result.query}&rdquo;
          </h2>
          <p className="text-xs text-[var(--text-muted)]">
            Mode: {CLASSIFICATION_LABEL[result.classification]} &middot;
            Normalized:{" "}
            <span className="font-mono">{result.normalized_query}</span>
          </p>
        </div>
        <Link
          href={`/discover?q=${encodeURIComponent(result.normalized_query)}`}
          className="text-xs font-medium text-[var(--accent-primary)] hover:underline"
        >
          Filter in full Discovery feed &rarr;
        </Link>
      </div>

      {result.exact_matches.length > 0 ? (
        <div className="space-y-2">
          <h3 className="text-xs font-medium uppercase tracking-wide text-[var(--text-muted)]">
            Direct &amp; Extension Matches
          </h3>
          <div className="space-y-2">
            {result.exact_matches.map((item) => (
              <CandidateRow key={item.name} item={item} />
            ))}
          </div>
        </div>
      ) : null}

      {result.variations.length > 0 ? (
        <div className="space-y-2">
          <h3 className="text-xs font-medium uppercase tracking-wide text-[var(--text-muted)]">
            Deterministic Variations
          </h3>
          <div className="space-y-2">
            {result.variations.slice(0, 8).map((item) => (
              <CandidateRow key={item.name} item={item} />
            ))}
          </div>
        </div>
      ) : null}

      {result.catalog_matches.length > 0 ? (
        <div className="space-y-2">
          <h3 className="text-xs font-medium uppercase tracking-wide text-[var(--text-muted)]">
            Catalog Matches ({result.catalog_matches.length})
          </h3>
          <div className="space-y-2">
            {result.catalog_matches.slice(0, 6).map((dom) => (
              <div
                key={dom.id}
                className="flex flex-wrap items-center justify-between gap-3 rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-3.5 py-2.5"
              >
                <div className="flex flex-wrap items-center gap-2.5">
                  <Link
                    href={`/domain/${encodeURIComponent(dom.name)}`}
                    className="font-mono text-sm font-medium text-[var(--text-primary)] hover:text-[var(--accent-primary)] hover:underline"
                  >
                    {dom.name}
                  </Link>
                  <AvailabilityBadge status={dom.availability_status} />
                  {dom.industries.slice(0, 2).map((ind) => (
                    <Badge key={ind}>{ind}</Badge>
                  ))}
                </div>
                <div className="flex items-center gap-2">
                  <ScoreBadge score={dom.score_total} />
                  <span className="font-mono text-xs text-[var(--text-primary)]">
                    {formatUsd(dom.best_reg_price_usd)}
                  </span>
                  <CopyButton value={dom.name} />
                  <Link
                    href={`/domain/${encodeURIComponent(dom.name)}`}
                    className="inline-flex h-7 items-center rounded-[var(--radius-sm)] border border-[var(--border-subtle)] px-2 text-xs font-medium text-[var(--text-primary)] hover:bg-[var(--bg-secondary)]"
                  >
                    Compare
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </div>
      ) : null}
    </section>
  );
}
