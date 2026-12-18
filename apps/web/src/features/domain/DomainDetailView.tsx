"use client";

import Link from "next/link";
import { RefreshCw } from "lucide-react";
import { useState } from "react";
import { AvailabilityBadge } from "@/components/ui/availability-badge";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { CopyButton } from "@/components/ui/copy-button";
import { SaveButton } from "@/components/ui/save-button";
import { ScoreBadge } from "@/components/ui/score-badge";
import type { DomainDetail } from "@/lib/api/types";
import { formatUsd, formatUtcTimestamp } from "@/lib/format";
import { PriceComparisonTable } from "./PriceComparisonTable";
import { ScoreBreakdownCard } from "./ScoreBreakdownCard";

interface DomainDetailViewProps {
  detail: DomainDetail;
  appMode: "demo" | "live";
}

export function DomainDetailView({ detail, appMode }: DomainDetailViewProps) {
  const { domain } = detail;
  const [recheckNotice, setRecheckNotice] = useState<string | null>(null);
  const [currentStatus, setCurrentStatus] = useState(
    domain.availability_status,
  );
  const [checkedAt, setCheckedAt] = useState(domain.availability_checked_at);

  async function handleRecheck() {
    if (appMode === "demo") {
      setRecheckNotice(
        "Demo mode: live registrar & RDAP re-verification activates in Milestone 2.",
      );
      return;
    }
    try {
      const res = await fetch(
        `/api/v1/domains/${encodeURIComponent(domain.name)}/availability`,
      );
      if (res.ok) {
        const snap = (await res.json()) as {
          status: string;
          checked_at: string | null;
        };
        setCurrentStatus(snap.status as typeof currentStatus);
        setCheckedAt(snap.checked_at);
        setRecheckNotice("Availability snapshot refreshed.");
      }
    } catch {
      setRecheckNotice("Unable to refresh availability right now.");
    }
  }

  return (
    <div className="space-y-8">
      <nav aria-label="Breadcrumb" className="text-xs text-[var(--text-muted)]">
        <ol className="flex flex-wrap items-center gap-1.5">
          <li>
            <Link href="/" className="hover:text-[var(--text-primary)]">
              Home
            </Link>
          </li>
          <li aria-hidden="true">/</li>
          <li>
            <Link href="/discover" className="hover:text-[var(--text-primary)]">
              Discover
            </Link>
          </li>
          <li aria-hidden="true">/</li>
          <li
            aria-current="page"
            className="font-mono text-[var(--text-primary)]"
          >
            {domain.name}
          </li>
        </ol>
      </nav>

      <header className="space-y-4 rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="space-y-2">
            <div className="flex flex-wrap items-center gap-2.5">
              <h1 className="font-mono text-2xl font-semibold tracking-tight text-[var(--text-primary)] sm:text-3xl">
                {domain.name}
              </h1>
              <AvailabilityBadge status={currentStatus} />
              {domain.is_premium ? <Badge>Premium</Badge> : null}
              {domain.is_demo ? (
                <Badge variant="accent">Demo data</Badge>
              ) : null}
            </div>
            <p className="text-xs text-[var(--text-muted)]">
              Last checked: {formatUtcTimestamp(checkedAt)} &middot; Source:{" "}
              <span className="font-mono">
                {domain.availability_source ?? "unverified"}
              </span>{" "}
              &middot; Length:{" "}
              <span className="font-mono">{domain.length}</span> chars &middot;
              Extension: <span className="font-mono">{domain.tld}</span>
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <CopyButton value={domain.name} label="Copy domain" />
            <SaveButton
              showLabel
              entry={{
                name: domain.name,
                tld: domain.tld,
                score_total: domain.score_total,
                best_reg_price_usd: domain.best_reg_price_usd,
                best_renew_price_usd: domain.best_renew_price_usd,
                best_three_year_cost_usd: domain.best_three_year_cost_usd,
                cheapest_registrar_name: domain.cheapest_registrar_name,
                industries: domain.industries,
                availability_status: currentStatus,
              }}
            />
            <Button variant="secondary" size="sm" onClick={handleRecheck}>
              <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Recheck availability</span>
            </Button>
          </div>
        </div>

        {recheckNotice ? (
          <p
            role="status"
            aria-live="polite"
            className="rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-3 py-2 text-xs text-[var(--text-muted)]"
          >
            {recheckNotice}
          </p>
        ) : null}

        {currentStatus === "taken" ? (
          <div className="rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] p-3 text-xs text-[var(--text-primary)]">
            This domain is currently marked <strong>taken</strong>. See the
            similar available alternatives below.
          </div>
        ) : null}

        <div className="grid gap-4 pt-2 sm:grid-cols-3">
          <div className="rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] p-3">
            <div className="text-xs text-[var(--text-muted)]">AI Score</div>
            <div className="mt-1">
              <ScoreBadge
                score={domain.score_total}
                label={domain.score_label}
                showLabel
              />
            </div>
          </div>
          <div className="rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] p-3">
            <div className="text-xs text-[var(--text-muted)]">
              Lowest Registration / Renewal
            </div>
            <div className="mt-1 font-mono text-sm font-semibold text-[var(--text-primary)]">
              {formatUsd(domain.best_reg_price_usd)}{" "}
              <span className="font-normal text-[var(--text-muted)]">
                / {formatUsd(domain.best_renew_price_usd)} yr
              </span>
            </div>
          </div>
          <div className="rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] p-3">
            <div className="text-xs text-[var(--text-muted)]">
              Estimated 3-Year Cost
            </div>
            <div className="mt-1 font-mono text-sm font-semibold text-[var(--text-primary)]">
              {formatUsd(domain.best_three_year_cost_usd)}{" "}
              <span className="text-xs font-normal text-[var(--text-muted)]">
                ({domain.cheapest_registrar_name ?? "—"})
              </span>
            </div>
          </div>
        </div>
      </header>

      {detail.price_comparison ? (
        <PriceComparisonTable
          comparison={detail.price_comparison}
          appMode={appMode}
          isAvailable={currentStatus === "available"}
        />
      ) : null}

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="space-y-4 rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] p-5 lg:col-span-1">
          <div className="flex items-center justify-between gap-2">
            <h2 className="text-base font-semibold text-[var(--text-primary)]">
              Domain Profile
            </h2>
            <Badge>AI-generated ({appMode === "demo" ? "Demo" : "LLM"})</Badge>
          </div>

          {detail.summary ? (
            <p className="text-sm text-[var(--text-muted)]">{detail.summary}</p>
          ) : null}

          <dl className="space-y-3 text-sm">
            <div>
              <dt className="text-xs font-medium text-[var(--text-muted)]">
                Pronunciation Guide
              </dt>
              <dd className="mt-0.5 font-mono text-xs text-[var(--text-primary)]">
                {detail.pronunciation_guide ?? "—"}
              </dd>
            </div>
            <div>
              <dt className="text-xs font-medium text-[var(--text-muted)]">
                Industries
              </dt>
              <dd className="mt-1 flex flex-wrap gap-1.5">
                {domain.industries.map((ind, idx) => {
                  const slug = domain.industry_slugs[idx];
                  return slug ? (
                    <Link
                      key={slug}
                      href={`/industries/${slug}`}
                      className="rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] px-2 py-0.5 text-xs text-[var(--text-primary)] hover:border-[var(--border-strong)]"
                    >
                      {ind}
                    </Link>
                  ) : (
                    <Badge key={ind}>{ind}</Badge>
                  );
                })}
              </dd>
            </div>
            <div>
              <dt className="text-xs font-medium text-[var(--text-muted)]">
                Suggested Use Cases
              </dt>
              <dd className="mt-1">
                <ul className="list-inside list-disc space-y-1 text-xs text-[var(--text-primary)]">
                  {detail.use_cases.map((uc) => (
                    <li key={uc}>{uc}</li>
                  ))}
                </ul>
              </dd>
            </div>
            <div>
              <dt className="text-xs font-medium text-[var(--text-muted)]">
                Keywords
              </dt>
              <dd className="mt-1 flex flex-wrap gap-1.5">
                {detail.keywords.map((kw) => (
                  <Badge key={kw}>{kw}</Badge>
                ))}
              </dd>
            </div>
          </dl>
        </div>

        <div className="lg:col-span-2">
          {detail.score ? <ScoreBreakdownCard score={detail.score} /> : null}
        </div>
      </div>

      {detail.similar_domains.length > 0 ? (
        <section
          aria-labelledby="similar-domains-heading"
          className="space-y-3"
        >
          <h2
            id="similar-domains-heading"
            className="text-base font-semibold text-[var(--text-primary)]"
          >
            Similar Available Domains
          </h2>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {detail.similar_domains.map((sim) => (
              <div
                key={sim.id}
                className="flex items-center justify-between gap-2 rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] p-3.5"
              >
                <div>
                  <Link
                    href={`/domain/${encodeURIComponent(sim.name)}`}
                    className="font-mono text-sm font-medium text-[var(--text-primary)] hover:text-[var(--accent-primary)] hover:underline"
                  >
                    {sim.name}
                  </Link>
                  <div className="mt-0.5 text-xs text-[var(--text-muted)]">
                    {formatUsd(sim.best_reg_price_usd)} &middot;{" "}
                    {sim.cheapest_registrar_name ?? "—"}
                  </div>
                </div>
                <ScoreBadge score={sim.score_total} />
              </div>
            ))}
          </div>
        </section>
      ) : null}
    </div>
  );
}
