import { PUBLIC_BRAND_NAME } from "@/lib/config";

export default function TermsPage() {
  return (
    <article className="mx-auto max-w-2xl space-y-4">
      <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
        Terms of Use
      </h1>
      <p className="text-xs text-[var(--text-muted)]">
        Draft terms reflecting Milestone 1 behavior — requires human / legal
        review prior to production launch.
      </p>
      <p className="text-sm text-[var(--text-muted)]">
        {PUBLIC_BRAND_NAME} provides domain availability snapshots, algorithmic
        discovery scores, and registrar pricing comparisons on an &ldquo;as
        is&rdquo; basis. Domain availability and promotional pricing can change
        at any time at the registrar checkout.
      </p>
      <p className="text-sm text-[var(--text-muted)]">
        Scores are opinions for discovery only and are not financial valuations,
        resale guarantees, or legal trademark clearances.
      </p>
    </article>
  );
}
