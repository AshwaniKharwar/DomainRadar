export default function HowPricingWorksPage() {
  return (
    <article className="mx-auto max-w-2xl space-y-4">
      <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
        How Pricing Comparison Works
      </h1>
      <p className="text-sm text-[var(--text-muted)]">
        We compare first-year registration, renewal, transfer, and estimated
        three-year total cost across registrars. Some extensions (such as{" "}
        <code>.ai</code>) enforce a two-year minimum registration period, which
        is factored into the three-year calculation.
      </p>
      <p className="text-sm text-[var(--text-muted)]">
        Promotional first-year rates that renew significantly higher are labeled
        alongside standard renewal rates so there are no surprises after year
        one.
      </p>
    </article>
  );
}
