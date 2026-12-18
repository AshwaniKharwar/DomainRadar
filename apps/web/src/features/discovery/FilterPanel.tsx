"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useId } from "react";
import { Button } from "@/components/ui/button";
import type { IndustrySummary, RegistrarSummary } from "@/lib/api/types";
import { POPULAR_EXTENSIONS } from "@/lib/config";

interface FilterPanelProps {
  industries: IndustrySummary[];
  registrars: RegistrarSummary[];
}

export function FilterPanel({ industries, registrars }: FilterPanelProps) {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const baseId = useId();

  function updateParam(key: string, value: string) {
    const params = new URLSearchParams(searchParams.toString());
    if (!value || value === "All" || value === "any" || value === "false") {
      params.delete(key);
    } else {
      params.set(key, value);
    }
    params.delete("cursor");
    const qs = params.toString();
    router.push(qs ? `${pathname}?${qs}` : pathname);
  }

  function handleReset() {
    const params = new URLSearchParams();
    const tab = searchParams.get("tab");
    if (tab) {
      params.set("tab", tab);
    }
    const qs = params.toString();
    router.push(qs ? `${pathname}?${qs}` : pathname);
  }

  const activeTld = searchParams.get("tld") ?? "All";
  const activeIndustry = searchParams.get("industry") ?? "";
  const activeSort = searchParams.get("sort") ?? "score_desc";
  const activeLimit = searchParams.get("limit") ?? "25";
  const activeTier = searchParams.get("pricing_tier") ?? "standard";
  const activeWordCount = searchParams.get("word_count") ?? "any";
  const activeRegistrar = searchParams.get("registrar") ?? "";
  const activeMinScore = searchParams.get("min_score") ?? "";
  const activeRegMax = searchParams.get("reg_max") ?? "";
  const activeLenMax = searchParams.get("length_max") ?? "";
  const excludeNumbers = searchParams.get("exclude_numbers") === "true";
  const excludeHyphens = searchParams.get("exclude_hyphens") === "true";
  const queryText = searchParams.get("q") ?? "";

  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        const formData = new FormData(e.currentTarget);
        const qVal = String(formData.get("q") ?? "").trim();
        updateParam("q", qVal);
      }}
      className="space-y-3 rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] p-4"
    >
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
        <div>
          <label
            htmlFor={`${baseId}-q`}
            className="mb-1 block text-xs font-medium text-[var(--text-muted)]"
          >
            Search
          </label>
          <div className="flex gap-1.5">
            <input
              id={`${baseId}-q`}
              name="q"
              type="search"
              defaultValue={queryText}
              placeholder="Filter name..."
              className="h-8 w-full rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-2.5 text-xs text-[var(--text-primary)]"
            />
            <Button type="submit" size="sm" variant="secondary">
              Apply
            </Button>
          </div>
        </div>

        <div>
          <label
            htmlFor={`${baseId}-industry`}
            className="mb-1 block text-xs font-medium text-[var(--text-muted)]"
          >
            Industry
          </label>
          <select
            id={`${baseId}-industry`}
            value={activeIndustry}
            onChange={(e) => updateParam("industry", e.target.value)}
            className="h-8 w-full rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-2 text-xs text-[var(--text-primary)]"
          >
            <option value="">All industries</option>
            {industries.map((ind) => (
              <option key={ind.slug} value={ind.slug}>
                {ind.name}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label
            htmlFor={`${baseId}-tld`}
            className="mb-1 block text-xs font-medium text-[var(--text-muted)]"
          >
            Extension
          </label>
          <select
            id={`${baseId}-tld`}
            value={activeTld}
            onChange={(e) => updateParam("tld", e.target.value)}
            className="h-8 w-full rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-2 font-mono text-xs text-[var(--text-primary)]"
          >
            {POPULAR_EXTENSIONS.map((ext) => (
              <option key={ext} value={ext}>
                {ext}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label
            htmlFor={`${baseId}-sort`}
            className="mb-1 block text-xs font-medium text-[var(--text-muted)]"
          >
            Sort by
          </label>
          <select
            id={`${baseId}-sort`}
            value={activeSort}
            onChange={(e) => updateParam("sort", e.target.value)}
            className="h-8 w-full rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-2 text-xs text-[var(--text-primary)]"
          >
            <option value="score_desc">Highest AI Score</option>
            <option value="reg_price_asc">Lowest Registration Price</option>
            <option value="renew_price_asc">Lowest Renewal Price</option>
            <option value="three_year_asc">Lowest 3-Year Cost</option>
            <option value="length_asc">Shortest Length</option>
            <option value="recent_desc">Most Recently Added</option>
          </select>
        </div>

        <div>
          <label
            htmlFor={`${baseId}-limit`}
            className="mb-1 block text-xs font-medium text-[var(--text-muted)]"
          >
            Rows per page
          </label>
          <select
            id={`${baseId}-limit`}
            value={activeLimit}
            onChange={(e) => updateParam("limit", e.target.value)}
            className="h-8 w-full rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-2 text-xs text-[var(--text-primary)]"
          >
            <option value="25">25</option>
            <option value="50">50</option>
            <option value="100">100</option>
          </select>
        </div>
      </div>

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-6">
        <div>
          <label
            htmlFor={`${baseId}-min-score`}
            className="mb-1 block text-xs font-medium text-[var(--text-muted)]"
          >
            Min AI Score
          </label>
          <select
            id={`${baseId}-min-score`}
            value={activeMinScore}
            onChange={(e) => updateParam("min_score", e.target.value)}
            className="h-8 w-full rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-2 text-xs text-[var(--text-primary)]"
          >
            <option value="">Any score</option>
            <option value="70">70+ (Good)</option>
            <option value="80">80+ (Very Good)</option>
            <option value="90">90+ (Excellent)</option>
          </select>
        </div>

        <div>
          <label
            htmlFor={`${baseId}-reg-max`}
            className="mb-1 block text-xs font-medium text-[var(--text-muted)]"
          >
            Max 1st-yr Price (USD)
          </label>
          <select
            id={`${baseId}-reg-max`}
            value={activeRegMax}
            onChange={(e) => updateParam("reg_max", e.target.value)}
            className="h-8 w-full rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-2 text-xs text-[var(--text-primary)]"
          >
            <option value="">Any price</option>
            <option value="10">Under $10</option>
            <option value="15">Under $15</option>
            <option value="35">Under $35</option>
            <option value="75">Under $75</option>
          </select>
        </div>

        <div>
          <label
            htmlFor={`${baseId}-len-max`}
            className="mb-1 block text-xs font-medium text-[var(--text-muted)]"
          >
            Max Length
          </label>
          <select
            id={`${baseId}-len-max`}
            value={activeLenMax}
            onChange={(e) => updateParam("length_max", e.target.value)}
            className="h-8 w-full rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-2 text-xs text-[var(--text-primary)]"
          >
            <option value="">Any length</option>
            <option value="6">Up to 6 chars</option>
            <option value="8">Up to 8 chars</option>
            <option value="12">Up to 12 chars</option>
          </select>
        </div>

        <div>
          <label
            htmlFor={`${baseId}-words`}
            className="mb-1 block text-xs font-medium text-[var(--text-muted)]"
          >
            Word Count
          </label>
          <select
            id={`${baseId}-words`}
            value={activeWordCount}
            onChange={(e) => updateParam("word_count", e.target.value)}
            className="h-8 w-full rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-2 text-xs text-[var(--text-primary)]"
          >
            <option value="any">Any</option>
            <option value="1">Single-word</option>
            <option value="2">Two-word</option>
          </select>
        </div>

        <div>
          <label
            htmlFor={`${baseId}-tier`}
            className="mb-1 block text-xs font-medium text-[var(--text-muted)]"
          >
            Pricing Tier
          </label>
          <select
            id={`${baseId}-tier`}
            value={activeTier}
            onChange={(e) => updateParam("pricing_tier", e.target.value)}
            className="h-8 w-full rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-2 text-xs text-[var(--text-primary)]"
          >
            <option value="standard">Standard only</option>
            <option value="premium">Premium only</option>
            <option value="all">Standard + Premium</option>
          </select>
        </div>

        <div>
          <label
            htmlFor={`${baseId}-registrar`}
            className="mb-1 block text-xs font-medium text-[var(--text-muted)]"
          >
            Cheapest Registrar
          </label>
          <select
            id={`${baseId}-registrar`}
            value={activeRegistrar}
            onChange={(e) => updateParam("registrar", e.target.value)}
            className="h-8 w-full rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-2 text-xs text-[var(--text-primary)]"
          >
            <option value="">Any registrar</option>
            {registrars.map((r) => (
              <option key={r.slug} value={r.slug}>
                {r.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
        <div className="flex flex-wrap items-center gap-4 text-xs text-[var(--text-primary)]">
          <label className="inline-flex cursor-pointer items-center gap-1.5">
            <input
              type="checkbox"
              checked={excludeNumbers}
              onChange={(e) =>
                updateParam("exclude_numbers", String(e.target.checked))
              }
              className="h-3.5 w-3.5 accent-[var(--accent-primary)]"
            />
            <span>Exclude numbers</span>
          </label>
          <label className="inline-flex cursor-pointer items-center gap-1.5">
            <input
              type="checkbox"
              checked={excludeHyphens}
              onChange={(e) =>
                updateParam("exclude_hyphens", String(e.target.checked))
              }
              className="h-3.5 w-3.5 accent-[var(--accent-primary)]"
            />
            <span>Exclude hyphens</span>
          </label>
        </div>

        <Button type="button" variant="ghost" size="sm" onClick={handleReset}>
          Reset filters
        </Button>
      </div>
    </form>
  );
}
