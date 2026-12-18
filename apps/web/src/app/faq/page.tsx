export default function FaqPage() {
  return (
    <article className="mx-auto max-w-2xl space-y-6">
      <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
        Frequently Asked Questions
      </h1>
      <div className="space-y-4 text-sm">
        <div>
          <h2 className="font-semibold text-[var(--text-primary)]">
            Why does the header say &ldquo;Demo data&rdquo;?
          </h2>
          <p className="mt-1 text-[var(--text-muted)]">
            In Milestone 1, the catalog runs on deterministic seeded sample data
            so every workflow can be tested locally without paid registrar
            credentials. Live registrar verification arrives in Milestone 2.
          </p>
        </div>
        <div>
          <h2 className="font-semibold text-[var(--text-primary)]">
            Do affiliate commissions affect which registrar is highlighted?
          </h2>
          <p className="mt-1 text-[var(--text-muted)]">
            No. Cheapest highlights and comparison sorting depend strictly on
            price and three-year total cost.
          </p>
        </div>
        <div>
          <h2 className="font-semibold text-[var(--text-primary)]">
            Does a high AI Score guarantee trademark safety or resale value?
          </h2>
          <p className="mt-1 text-[var(--text-muted)]">
            No. Scores reflect naming ergonomics and extension quality only.
            Trademarks are not automatically checked.
          </p>
        </div>
      </div>
    </article>
  );
}
