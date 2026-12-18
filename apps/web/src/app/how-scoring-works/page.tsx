export default function HowScoringWorksPage() {
  return (
    <article className="mx-auto max-w-2xl space-y-4">
      <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
        How Scoring Works
      </h1>
      <p className="text-sm text-[var(--text-muted)]">
        Every domain receives a transparent 0–100 score built from weighted
        factors: Brandability (20%), Memorability (15%), Pronounceability (15%),
        Industry Relevance (15%), Length (10%), Extension Quality (10%), Trend
        Relevance (10%), and Affordability (5%).
      </p>
      <p className="text-sm text-[var(--text-muted)]">
        When trend signals are not yet active, Trend Relevance is excluded and
        the remaining weights are renormalized to 100%, shown explicitly in each
        domain&apos;s breakdown table.
      </p>
      <p className="text-sm text-[var(--text-muted)]">
        <strong>Important:</strong> Scores are discoverability opinions—not
        financial appraisals, resale guarantees, or trademark clearance checks.
      </p>
    </article>
  );
}
