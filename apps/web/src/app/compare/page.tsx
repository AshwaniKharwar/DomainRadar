import { EmptyState } from "@/components/ui/empty-state";

export default function ComparePage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
          Registrar Price Comparison
        </h1>
        <p className="mt-1 text-sm text-[var(--text-muted)]">
          Neutral registration, renewal, transfer, and 3-year cost comparison.
        </p>
      </div>
      <EmptyState
        title="Price comparison tables arrive in Milestone 1–2"
        description="Demo registrar comparison data ships in Milestone 1; live verified registrar adapters ship in Milestone 2 after provider documentation review."
      />
    </div>
  );
}
