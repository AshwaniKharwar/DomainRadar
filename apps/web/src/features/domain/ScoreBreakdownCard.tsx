import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { ScoreBadge } from "@/components/ui/score-badge";
import type { DomainScore } from "@/lib/api/types";

interface ScoreBreakdownCardProps {
  score: DomainScore;
}

export function ScoreBreakdownCard({ score }: ScoreBreakdownCardProps) {
  return (
    <section
      aria-labelledby="score-breakdown-heading"
      className="space-y-4 rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] p-5"
    >
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2
            id="score-breakdown-heading"
            className="text-base font-semibold text-[var(--text-primary)]"
          >
            Domain Score Breakdown
          </h2>
          <p className="text-xs text-[var(--text-muted)]">
            Weights: <span className="font-mono">{score.weights_version}</span>{" "}
            &middot; Model: <span className="font-mono">{score.model}</span>
          </p>
        </div>
        <ScoreBadge score={score.total} label={score.label} showLabel />
      </div>

      {!score.trend_active ? (
        <p className="rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] px-3 py-2 text-xs text-[var(--text-muted)]">
          Trend relevance is currently inactive (trend data arrives in Milestone
          4). Active factor weights are renormalized to 100%.
        </p>
      ) : null}

      <div
        tabIndex={0}
        role="region"
        aria-labelledby="score-table-caption"
        className="table-region"
      >
        <table className="responsive-table">
          <caption id="score-table-caption" className="visually-hidden">
            Per-factor domain score breakdown
          </caption>
          <thead>
            <tr>
              <th scope="col">Factor</th>
              <th scope="col">Method</th>
              <th scope="col">Raw Score</th>
              <th scope="col">Base Weight</th>
              <th scope="col">Effective Weight</th>
              <th scope="col">Contribution</th>
            </tr>
          </thead>
          <tbody>
            {score.factors.map((f) => (
              <tr key={f.key}>
                <th
                  scope="row"
                  className="font-medium text-[var(--text-primary)]"
                >
                  {f.label}
                </th>
                <td data-label="Method">
                  <Badge>{f.method}</Badge>
                </td>
                <td data-label="Raw Score" className="font-mono text-xs">
                  {f.raw_score !== null ? `${f.raw_score}/100` : "—"}
                </td>
                <td data-label="Base Weight" className="font-mono text-xs">
                  {f.base_weight}%
                </td>
                <td data-label="Effective Weight" className="font-mono text-xs">
                  {f.effective_weight.toFixed(1)}%
                </td>
                <td
                  data-label="Contribution"
                  className="font-mono text-xs font-medium"
                >
                  {f.weighted_contribution.toFixed(1)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="space-y-1 border-t border-[var(--border-subtle)] pt-3 text-xs text-[var(--text-muted)]">
        <p>
          <strong>Trademark clearance:</strong> Not checked. Always verify
          trademark registers (USPTO, EUIPO, WIPO) before adopting a brand.
        </p>
        <p>
          <strong>Disclaimer:</strong> This score is an algorithmic opinion for
          discovery, not a financial valuation or resale guarantee.{" "}
          <Link
            href="/how-scoring-works"
            className="text-[var(--accent-primary)] underline underline-offset-2"
          >
            How scoring works
          </Link>
          .
        </p>
      </div>
    </section>
  );
}
