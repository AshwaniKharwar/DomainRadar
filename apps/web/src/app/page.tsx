import Link from "next/link";
import { Search } from "lucide-react";
import { AvailabilityBadge } from "@/components/ui/availability-badge";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ScoreBadge } from "@/components/ui/score-badge";
import { SearchResultsPanel } from "@/features/search/SearchResultsPanel";
import {
  fetchAppMeta,
  fetchCatalogStats,
  fetchDomainsFeed,
  searchDomainsServer,
} from "@/lib/api/server";
import { POPULAR_EXTENSIONS } from "@/lib/config";
import { formatUsd, formatUtcTimestamp } from "@/lib/format";

interface HomePageProps {
  searchParams: Promise<{ q?: string; tld?: string }>;
}

export default async function HomePage({ searchParams }: HomePageProps) {
  const params = await searchParams;
  const q = params.q?.trim() ?? "";
  const tld = params.tld?.trim() || undefined;

  const [meta, stats, searchResult, picksPage] = await Promise.all([
    fetchAppMeta(),
    fetchCatalogStats(),
    q ? searchDomainsServer(q, tld) : Promise.resolve(null),
    fetchDomainsFeed({ tab: "todays_picks", limit: 25 }),
  ]);

  const featuredPicks = picksPage?.items.slice(0, 8) ?? [];

  return (
    <div className="space-y-10">
      <section className="mx-auto max-w-2xl space-y-5 pt-4 text-center">
        <h1 className="text-3xl font-semibold tracking-tight text-[var(--text-primary)] sm:text-4xl">
          Find a domain worth building on.
        </h1>
        <p className="text-sm text-[var(--text-muted)] sm:text-base">
          Discover available domain names across trending industries and compare
          prices from leading registrars.
        </p>

        <form action="/" method="get" className="flex gap-2">
          <label htmlFor="hero-search" className="visually-hidden">
            Search a domain, keyword, or startup idea
          </label>
          <div className="relative flex-1">
            <Search
              className="pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-[var(--text-muted)]"
              aria-hidden="true"
            />
            <input
              id="hero-search"
              name="q"
              type="search"
              defaultValue={q}
              placeholder="Search a domain, keyword, or startup idea..."
              className="h-10 w-full rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] pr-3 pl-9 text-sm text-[var(--text-primary)] placeholder:text-[var(--text-muted)]"
            />
          </div>
          {tld ? <input type="hidden" name="tld" value={tld} /> : null}
          <Button type="submit" size="md" className="h-10 px-5">
            Search
          </Button>
        </form>

        <div
          aria-label="Extension quick filters"
          className="flex flex-wrap items-center justify-center gap-1.5"
        >
          {POPULAR_EXTENSIONS.map((ext) => (
            <Link
              key={ext}
              href={
                ext === "All"
                  ? "/discover"
                  : `/discover?tld=${encodeURIComponent(ext)}`
              }
              className="inline-flex min-h-7 items-center rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] px-2.5 py-1 font-mono text-xs text-[var(--text-muted)] transition-colors hover:border-[var(--border-strong)] hover:text-[var(--text-primary)]"
            >
              {ext}
            </Link>
          ))}
        </div>
      </section>

      {stats && stats.available_domains > 0 ? (
        <section
          aria-label="Catalog statistics"
          className="grid grid-cols-2 gap-3 rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] p-4 sm:grid-cols-4"
        >
          <div>
            <div className="text-xs text-[var(--text-muted)]">
              Available Domains
            </div>
            <div className="mt-0.5 font-mono text-lg font-semibold text-[var(--text-primary)]">
              {stats.available_domains}
            </div>
          </div>
          <div>
            <div className="text-xs text-[var(--text-muted)]">
              Industries Covered
            </div>
            <div className="mt-0.5 font-mono text-lg font-semibold text-[var(--text-primary)]">
              {stats.industries_covered}
            </div>
          </div>
          <div>
            <div className="text-xs text-[var(--text-muted)]">
              Registrars Compared
            </div>
            <div className="mt-0.5 font-mono text-lg font-semibold text-[var(--text-primary)]">
              {stats.registrars_compared}
            </div>
          </div>
          <div>
            <div className="text-xs text-[var(--text-muted)]">Last Updated</div>
            <div className="mt-1 text-xs font-medium text-[var(--text-primary)]">
              {formatUtcTimestamp(stats.last_updated_at)}
              {stats.is_demo ? " (Demo)" : ""}
            </div>
          </div>
        </section>
      ) : null}

      {searchResult ? <SearchResultsPanel result={searchResult} /> : null}

      {featuredPicks.length > 0 ? (
        <section aria-labelledby="todays-picks-heading" className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <h2
                id="todays-picks-heading"
                className="text-lg font-semibold text-[var(--text-primary)]"
              >
                Today&apos;s Picks
              </h2>
              {meta.app_mode === "demo" ? (
                <Badge variant="accent">Demo data</Badge>
              ) : null}
            </div>
            <Link
              href="/discover"
              className="text-xs font-medium text-[var(--accent-primary)] hover:underline"
            >
              Browse full Discovery feed &rarr;
            </Link>
          </div>

          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {featuredPicks.map((item) => (
              <Link
                key={item.id}
                href={`/domain/${encodeURIComponent(item.name)}`}
                className="flex flex-col justify-between gap-3 rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] p-4 transition-colors hover:border-[var(--border-strong)] hover:bg-[var(--bg-secondary)]"
              >
                <div className="space-y-1.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono text-sm font-semibold text-[var(--text-primary)]">
                      {item.name}
                    </span>
                    <ScoreBadge score={item.score_total} />
                  </div>
                  <div className="flex flex-wrap items-center gap-1.5">
                    <AvailabilityBadge status={item.availability_status} />
                    {item.industries[0] ? (
                      <Badge>{item.industries[0]}</Badge>
                    ) : null}
                  </div>
                </div>
                <div className="flex items-center justify-between border-t border-[var(--border-subtle)] pt-2 text-xs text-[var(--text-muted)]">
                  <span className="font-mono font-medium text-[var(--text-primary)]">
                    {formatUsd(item.best_reg_price_usd)}
                  </span>
                  <span>{item.cheapest_registrar_name ?? "—"}</span>
                </div>
              </Link>
            ))}
          </div>
        </section>
      ) : null}
    </div>
  );
}
