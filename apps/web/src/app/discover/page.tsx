import { EmptyState } from "@/components/ui/empty-state";

export default function DiscoverPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
          Discover Domains
        </h1>
        <p className="mt-1 text-sm text-[var(--text-muted)]">
          Sortable, keyset-paginated domain discovery feed with registrar price
          comparison.
        </p>
      </div>
      <EmptyState
        title="No domains loaded yet"
        description="The discovery feed, URL-synced filters, and 200+ demo-seeded domains will appear here in Milestone 1."
      />
    </div>
  );
}
