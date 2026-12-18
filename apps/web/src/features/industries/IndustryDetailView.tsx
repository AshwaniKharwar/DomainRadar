import Link from "next/link";
import { AvailabilityBadge } from "@/components/ui/availability-badge";
import { Badge } from "@/components/ui/badge";
import { ScoreBadge } from "@/components/ui/score-badge";
import type { DomainFeedItem, IndustryDetail } from "@/lib/api/types";
import { formatUsd, formatUtcTimestamp } from "@/lib/format";

interface IndustryDetailViewProps {
  detail: IndustryDetail;
}

function DomainMiniList({
  title,
  items,
}: {
  title: string;
  items: DomainFeedItem[];
}) {
  if (items.length === 0) {
    return null;
  }
  return (
    <section className="space-y-3">
      <h2 className="text-base font-semibold text-[var(--text-primary)]">
        {title}
      </h2>
      <div className="divide-y divide-[var(--border-subtle)] rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-primary)]">
        {items.map((dom) => (
          <div
            key={dom.id}
            className="flex flex-wrap items-center justify-between gap-3 px-4 py-2.5"
          >
            <div className="flex items-center gap-2">
              <Link
                href={`/domain/${encodeURIComponent(dom.name)}`}
                className="font-mono text-sm font-medium text-[var(--text-primary)] hover:text-[var(--accent-primary)] hover:underline"
              >
                {dom.name}
              </Link>
              <AvailabilityBadge status={dom.availability_status} />
            </div>
            <div className="flex items-center gap-3 text-xs">
              <ScoreBadge score={dom.score_total} />
              <span className="font-mono text-[var(--text-primary)]">
                {formatUsd(dom.best_reg_price_usd)}
              </span>
              <span className="text-[var(--text-muted)]">
                {dom.cheapest_registrar_name ?? "—"}
              </span>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

export function IndustryDetailView({ detail }: IndustryDetailViewProps) {
  const { industry } = detail;

  return (
    <div className="space-y-8">
      <nav aria-label="Breadcrumb" className="text-xs text-[var(--text-muted)]">
        <ol className="flex flex-wrap items-center gap-1.5">
          <li>
            <Link
              href="/industries"
              className="hover:text-[var(--text-primary)]"
            >
              Industries
            </Link>
          </li>
          <li aria-hidden="true">/</li>
          <li aria-current="page" className="text-[var(--text-primary)]">
            {industry.name}
          </li>
        </ol>
      </nav>

      <header className="space-y-3 border-b border-[var(--border-subtle)] pb-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
            {industry.name}
          </h1>
          <Link
            href={`/discover?industry=${encodeURIComponent(industry.slug)}`}
            className="inline-flex h-8 items-center rounded-[var(--radius-sm)] border border-[var(--border-subtle)] px-3 text-xs font-medium text-[var(--text-primary)] hover:bg-[var(--bg-secondary)]"
          >
            Browse all in Discover &rarr;
          </Link>
        </div>
        <p className="max-w-2xl text-sm text-[var(--text-muted)]">
          {industry.description}
        </p>
        <div className="flex flex-wrap items-center gap-4 text-xs text-[var(--text-muted)]">
          <span>
            <strong className="font-mono text-[var(--text-primary)]">
              {industry.verified_domain_count}
            </strong>{" "}
            available domains
          </span>
          <span>
            Last verified: {formatUtcTimestamp(industry.last_verified_at)}
          </span>
        </div>
      </header>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="space-y-2 rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] p-4">
          <h2 className="text-xs font-medium uppercase tracking-wide text-[var(--text-muted)]">
            Top Keywords
          </h2>
          <div className="flex flex-wrap gap-1.5">
            {detail.top_keywords.map((kw) => (
              <Link
                key={kw}
                href={`/discover?industry=${encodeURIComponent(industry.slug)}&q=${encodeURIComponent(kw)}`}
                className="rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-2 py-0.5 text-xs text-[var(--text-primary)] hover:border-[var(--border-strong)]"
              >
                {kw}
              </Link>
            ))}
          </div>
        </div>

        <div className="space-y-2 rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] p-4">
          <h2 className="text-xs font-medium uppercase tracking-wide text-[var(--text-muted)]">
            Relevant Extensions
          </h2>
          <div className="flex flex-wrap gap-1.5">
            {detail.relevant_extensions.map((ext) => (
              <Link
                key={ext}
                href={`/discover?industry=${encodeURIComponent(industry.slug)}&tld=${encodeURIComponent(ext)}`}
                className="rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-2 py-0.5 font-mono text-xs text-[var(--text-primary)] hover:border-[var(--border-strong)]"
              >
                {ext}
              </Link>
            ))}
          </div>
        </div>
      </div>

      <div className="grid gap-8 lg:grid-cols-2">
        <DomainMiniList
          title="Top Available Domains"
          items={detail.top_domains}
        />
        <DomainMiniList
          title="Newly Discovered"
          items={detail.newest_domains}
        />
        <DomainMiniList
          title="Short & Brandable"
          items={detail.short_domains}
        />
        <DomainMiniList
          title="Affordable Picks"
          items={detail.affordable_domains}
        />
      </div>

      {detail.related_industries.length > 0 ? (
        <section className="space-y-3 border-t border-[var(--border-subtle)] pt-6">
          <h2 className="text-sm font-semibold text-[var(--text-primary)]">
            Related Industries
          </h2>
          <div className="flex flex-wrap gap-2">
            {detail.related_industries.map((rel) => (
              <Link
                key={rel.slug}
                href={`/industries/${rel.slug}`}
                className="inline-flex items-center gap-1.5 rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-3 py-1.5 text-xs text-[var(--text-primary)] hover:bg-[var(--bg-secondary)]"
              >
                <span>{rel.name}</span>
                <Badge>{rel.verified_domain_count}</Badge>
              </Link>
            ))}
          </div>
        </section>
      ) : null}
    </div>
  );
}
