import { EmptyState } from "@/components/ui/empty-state";

export default function SavedPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
          Saved Domains
        </h1>
        <p className="mt-1 text-sm text-[var(--text-muted)]">
          Keep shortlisted domains locally or synced to your account.
        </p>
      </div>
      <EmptyState
        title="No saved domains yet"
        description="Local shortlist saving ships in Milestone 1; account sync, collections, CSV export, and email watchlists arrive in Milestone 4."
      />
    </div>
  );
}
